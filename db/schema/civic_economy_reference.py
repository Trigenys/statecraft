"""Research-only observed public economic outcomes and individual appraisal.
No automatic change of Big Five, no election prediction or national calibration.
"""
import json
from runtime_reference import require,Rejected,canonical,Envelope,fingerprint
from causal_reference import EventRegistry,PolicyRegistry,Plan
from qualify_transactions import access

RULE='economic-appraisal'
RULE_SOURCE=canonical({'kind':'TEST_APPRAISAL','model':'economic-appraisal-1'})
DDL="""
CREATE TABLE r03_civic_opinion(
 world_id TEXT NOT NULL, actor TEXT NOT NULL, trust INTEGER NOT NULL CHECK(trust BETWEEN 0 AND 100),
 PRIMARY KEY(world_id,actor), FOREIGN KEY(world_id,actor) REFERENCES character_psychology(world_id,character_id)
) STRICT;
CREATE TABLE r03_civic_appraisal(
 world_id TEXT NOT NULL, actor TEXT NOT NULL, source_fact TEXT NOT NULL, observation_id TEXT NOT NULL,
 appraisal_fact TEXT NOT NULL, stress_before INTEGER NOT NULL, stress_after INTEGER NOT NULL,
 trust_before INTEGER NOT NULL, trust_after INTEGER NOT NULL,
 PRIMARY KEY(world_id,actor,source_fact), UNIQUE(world_id,appraisal_fact),
 FOREIGN KEY(world_id,actor) REFERENCES r03_civic_opinion(world_id,actor),
 FOREIGN KEY(world_id,source_fact) REFERENCES domain_fact(world_id,fact_id),
 FOREIGN KEY(world_id,observation_id,actor) REFERENCES actor_observation(world_id,observation_id,character_030_character_id),
 FOREIGN KEY(world_id,appraisal_fact) REFERENCES domain_fact(world_id,fact_id),
 CHECK(stress_before BETWEEN 0 AND 100 AND stress_after BETWEEN 0 AND 100 AND trust_before BETWEEN 0 AND 100 AND trust_after BETWEEN 0 AND 100)
) STRICT;
"""
def deny(ok,reason):
    if not ok: raise Rejected(reason)

def clamp(x): return max(0,min(100,x))

def signal(tick,evidence):
    return dict(period=tick,fuel_price=evidence['upstream_price']['firm'],
                food_units=sum(evidence['food_sold'].values()),unmet=evidence['unmet'],
                subsidy=evidence['subsidy'])

def response(stress,trust,neuroticism,resilience,data,previous):
    # Synthetic hypothesis: observed price pressure and shortage raise stress;
    # relief is perceived only through observed improvement, not government intention.
    pressure=min(100,max(0,data['fuel_price']-100)+5*data['unmet'])
    gain=(pressure*(50+neuroticism)*(100-resilience))//100000
    recovery=3 if pressure==0 else 0
    improvement=previous is not None and data['fuel_price']<previous['fuel_price'] and data['unmet']<=previous['unmet']
    if improvement: recovery+=5
    return clamp(stress+gain-recovery),clamp(trust-pressure//20+(5 if improvement and data['subsidy']>0 else 0))

def install(k,readers,on_appraisal=None):
    readers=tuple(sorted(readers))
    require(len(readers)==len(set(readers)) and all(type(a) is str and a for a in readers),'invalid audience')
    events=EventRegistry(); routes=PolicyRegistry(events)
    def verify(db,e,s):
        row=db.execute("SELECT evidence FROM r03_unified_period WHERE world_id=? AND tick=? AND command_id=?",(e.world,e.tick,e.command)).fetchone()
        return bool(row and s==signal(e.tick,json.loads(row[0])))
    events.register('MM','PublicEconomicOutcome','1','SettleUnifiedPeriod',verify)
    routes.register('public-bulletin','1',('MM','PublicEconomicOutcome','1'),
        lambda f:[Plan('bulletin','MO','PublishEconomicBulletin','1',{'period':f.tick},0,'PUBLICATION_OBSERVATION')])
    def hook(db,e,k,evidence):
        f=events.emit(db,k,e,'public-economy-'+str(e.tick),'PublicEconomicOutcome','1',signal(e.tick,evidence))
        routes.route(db,k,f)
    def publish(db,e,k):
        row=db.execute("SELECT source_realm,source_ref FROM domain_fact WHERE world_id=? AND fact_id=?",(e.world,e.cause)).fetchone()
        deny(row and row[0]=='MM','NO_PUBLIC_OUTCOME')
        source=json.loads(row[1]); data=source['source']
        deny(source['event']=='PublicEconomicOutcome' and data['period']==e.payload['period'],'WRONG_OUTCOME')
        pid='bulletin-'+str(data['period'])
        db.execute("INSERT INTO publication VALUES(?,?,?,'PUBLIC')",(e.world,pid,e.tick))
        db.execute("INSERT INTO information_claim VALUES(?,?,'REPORT',NULL,?,?,?)",(e.world,pid,canonical({'kind':'TEST_PUBLIC_ECONOMY',**data}),pid,e.cause))
        for actor in readers:
            sid='read-'+pid+'-'+actor
            k.enqueue(db,Envelope(e.world,sid,sid,'MO','ReadEconomicBulletin','1',e.tick+1,'DUE_AUTHORITY',0,e.cause,{'actor':actor,'claim':pid}))
    def read(db,e,k):
        actor=e.payload['actor']; claim=e.payload['claim']
        deny(actor in readers and access(db,e.world,actor,claim,e.tick)=='PUBLIC','NO_PUBLIC_EXPOSURE')
        deny(db.execute("SELECT 1 FROM character WHERE world_id=? AND character_id=? AND life_status='ALIVE'",(e.world,actor)).fetchone(),'ACTOR_UNAVAILABLE')
        row=db.execute("SELECT source_fact_id,source_ref FROM information_claim WHERE world_id=? AND claim_id=?",(e.world,claim)).fetchone()
        deny(row and row[0]==e.cause and json.loads(row[1]).get('kind')=='TEST_PUBLIC_ECONOMY','NOT_ECONOMIC_BULLETIN')
        oid='obs-'+e.command
        db.execute("INSERT INTO actor_observation VALUES(?,?,?,'PUBLIC',?,?,NULL)",(e.world,oid,e.tick,actor,claim))
        db.execute("INSERT INTO memory VALUES(?,?,?,?,?,?)",(e.world,'m-'+oid,e.tick,50,actor,oid))
        sid='appraise-'+e.command
        k.enqueue(db,Envelope(e.world,sid,sid,'CA','AppraiseEconomicBulletin','1',e.tick,'AUTONOMOUS_INTENT',0,e.cause,{'actor':actor,'observation':oid}))
    def appraise(db,e,k):
        actor=e.payload['actor']; oid=e.payload['observation']
        row=db.execute("""SELECT o.claim_claim_id,o.observed_at,c.source_fact_id,c.source_ref FROM actor_observation o
         JOIN information_claim c ON c.world_id=o.world_id AND c.claim_id=o.claim_claim_id
         WHERE o.world_id=? AND o.observation_id=? AND o.character_030_character_id=? AND o.visibility='PUBLIC' AND o.observed_at<=?""",
         (e.world,oid,actor,e.tick)).fetchone()
        deny(actor in readers and row and row[2]==e.cause and access(db,e.world,actor,row[0],row[1])=='PUBLIC','NO_OBSERVED_OUTCOME')
        data=json.loads(row[3]); deny(data.get('kind')=='TEST_PUBLIC_ECONOMY','WRONG_CLAIM')
        source=db.execute("SELECT source_ref,source_realm FROM domain_fact WHERE world_id=? AND fact_id=?",(e.world,e.cause)).fetchone()
        deny(source and source[1]=='MM' and json.loads(source[0])['event']=='PublicEconomicOutcome' and data=={'kind':'TEST_PUBLIC_ECONOMY',**json.loads(source[0])['source']},'UNVERIFIED_BULLETIN')
        deny(not db.execute("SELECT 1 FROM r03_civic_appraisal WHERE world_id=? AND actor=? AND source_fact=?",(e.world,actor,e.cause)).fetchone(),'OUTCOME_ALREADY_APPRAISED')
        rules=db.execute("""SELECT version,source_ref FROM rule_version WHERE world_id=? AND rule_id=? AND world_country_034_country_instance_id='c'
         AND valid_interval_from<=? AND (valid_interval_to IS NULL OR valid_interval_to>?) AND recorded_at<=?""",
         (e.world,RULE,e.tick,e.tick,e.tick)).fetchall()
        deny(rules==[('1',RULE_SOURCE)],'NO_EFFECTIVE_APPRAISAL_RULE')
        profile=db.execute("""SELECT p.stress,p.resilience,t.value,o.trust FROM character_psychology p
          JOIN character_trait_state t ON t.world_id=p.world_id AND t.character_id=p.character_id AND t.dimension='neuroticism'
          JOIN r03_civic_opinion o ON o.world_id=p.world_id AND o.actor=p.character_id
          JOIN character c ON c.world_id=p.world_id AND c.character_id=p.character_id AND c.life_status='ALIVE'
          WHERE p.world_id=? AND p.character_id=?""",(e.world,actor)).fetchone()
        deny(profile,'NO_LIVE_PROFILE')
        prior=db.execute("""SELECT f.source_ref FROM r03_civic_appraisal a JOIN domain_fact f ON f.world_id=a.world_id AND f.fact_id=a.source_fact
          WHERE a.world_id=? AND a.actor=? ORDER BY f.occurred_at DESC,f.commit_sequence DESC LIMIT 1""",(e.world,actor)).fetchone()
        previous=json.loads(prior[0])['source'] if prior else None
        deny(previous is None or previous['period']<data['period'],'OUT_OF_ORDER_OUTCOME')
        stress,resilience,neuroticism,trust=profile
        next_stress,next_trust=response(stress,trust,neuroticism,resilience,data,previous)
        fid='civic-'+fingerprint({'world':e.world,'actor':actor,'fact':e.cause})
        seq=db.execute("SELECT coalesce(max(commit_sequence),0)+1 FROM domain_fact WHERE world_id=?",(e.world,)).fetchone()[0]
        body=canonical({'event':'EconomicAppraisal','actor':actor,'observation':oid,'command':e.command,'stress':next_stress,'trust':next_trust})
        db.execute("INSERT INTO domain_fact VALUES(?,?,'CA',?,?,?,?,'1',?)",(e.world,fid,body,e.tick,e.tick,RULE,seq))
        db.execute("INSERT INTO causal_link VALUES(?,?,?,'ECONOMIC_APPRAISAL',?,'1',NULL)",(e.world,e.cause,fid,RULE))
        db.execute("UPDATE character_psychology SET stress=?,last_revision_at=?,last_fact_id=? WHERE world_id=? AND character_id=?",(next_stress,e.tick,fid,e.world,actor))
        db.execute("UPDATE r03_civic_opinion SET trust=? WHERE world_id=? AND actor=?",(next_trust,e.world,actor))
        db.execute("INSERT INTO character_appraisal_receipt VALUES(?,?,?,?, '1',?)",(e.world,actor,oid,RULE,fid))
        db.execute("INSERT INTO r03_civic_appraisal VALUES(?,?,?,?,?,?,?,?,?)",(e.world,actor,e.cause,oid,fid,stress,next_stress,trust,next_trust))
        if on_appraisal is not None: on_appraisal(db,e,k,fid)
    def fields(p,keys):return set(p)==set(keys) and all(type(v) is str and bool(v) for v in p.values())
    for realm,kind,valid,handler in [
        ('MO','PublishEconomicBulletin',lambda p:set(p)=={'period'} and type(p['period']) is int,publish),
        ('MO','ReadEconomicBulletin',lambda p:fields(p,('actor','claim')),read),
        ('CA','AppraiseEconomicBulletin',lambda p:fields(p,('actor','observation')),appraise)]:
        k.registry.register(realm,kind,'1',valid,handler)
    return hook
