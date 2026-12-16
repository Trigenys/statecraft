"""Research reference: actual economic fact -> observed ministerial report -> budgeted decision.
Single scoped fictional policy, no national law or general autonomous policy optimization.
"""
from dataclasses import replace
import json
from runtime_reference import Registry,Kernel,Envelope,Rejected,require,canonical
from causal_reference import EventRegistry,PolicyRegistry,Plan
from government_reference import Government,Portfolio
from authority_reference import Request
from qualify_transactions import access,cents
from qualify_economic_reference import amount
from unified_reference import install as economy

DDL="""
CREATE TABLE r03_subsidy_decision(
 world_id TEXT NOT NULL, target_tick INTEGER NOT NULL, command_id TEXT NOT NULL, observation_id TEXT NOT NULL,
 commitment_id TEXT NOT NULL, rate INTEGER NOT NULL CHECK(rate>0), ceiling INTEGER NOT NULL CHECK(ceiling>0),
 actual INTEGER CHECK(actual>=0 AND actual<=ceiling),
 PRIMARY KEY(world_id,target_tick), UNIQUE(world_id,command_id), UNIQUE(world_id,observation_id),
 FOREIGN KEY(world_id,command_id) REFERENCES command_receipt(world_id,command_id),
 FOREIGN KEY(world_id,observation_id) REFERENCES actor_observation(world_id,observation_id),
 FOREIGN KEY(world_id,commitment_id) REFERENCES commitment(world_id,commitment_id)
) STRICT;
"""
def deny(ok,reason):
    if not ok: raise Rejected(reason)

def install(authority,minister,executive,startups,vacancies,preferences,policies,demand,social=None,crisis=None):
    k=Kernel(Registry()); events=EventRegistry(); routes=PolicyRegistry(events)
    rate=30; max_imports=40; ceiling=rate*max_imports
    social_hook=None if social is None else social(k)
    def verify(db,e,s):
        row=db.execute("SELECT evidence FROM r03_unified_period WHERE world_id=? AND tick=? AND command_id=?",(e.world,e.tick,e.command)).fetchone()
        return bool(row and s=={'period':e.tick,'severity':max(0,100-json.loads(row[0])['upstream_output']['firm'])})
    events.register('MM','EnergyOutputObserved','1','SettleUnifiedPeriod',verify)
    crisis_hook=None if crisis is None else crisis(k,events)
    routes.register('sector-report','1',('MM','EnergyOutputObserved','1'),lambda f:[Plan('report','MO','PublishEnergyReport','1',{'period':f.tick},0,'PUBLICATION_OBSERVATION')])
    def hook(db,e,k,evidence):
        decision=db.execute("SELECT commitment_id,ceiling,actual FROM r03_subsidy_decision WHERE world_id=? AND target_tick=?",(e.world,e.tick)).fetchone()
        if decision:
            cid,cap,actual=decision; spent=evidence['subsidy']
            require(actual is None and 0<=spent<=cap,'subsidy commitment mismatch')
            require(db.execute("SELECT amount,status FROM commitment WHERE world_id=? AND commitment_id=?",(e.world,cid)).fetchone()==(amount(cap),'RESERVED'),'missing reserved budget')
            db.execute("UPDATE commitment SET amount=?,status=? WHERE world_id=? AND commitment_id=?",
                (amount(spent) if spent else amount(cap),'SETTLED' if spent else 'CANCELLED',e.world,cid))
            db.execute("UPDATE r03_subsidy_decision SET actual=? WHERE world_id=? AND target_tick=?",(spent,e.world,e.tick))
        # One diagnostic at the beginning of this bounded scenario; later periods retain outcome evidence.
        if e.payload['index']==0 or crisis_hook is not None:
            f=events.emit(db,k,e,'energy-'+str(e.tick),'EnergyOutputObserved','1',
                           {'period':e.tick,'severity':max(0,100-evidence['upstream_output']['firm'])})
            if e.payload['index']==0: routes.route(db,k,f)
            if crisis_hook is not None: crisis_hook(db,k,f)
        if social_hook is not None: social_hook(db,e,k,evidence)
    def policy(db,e,p):
        row=db.execute("SELECT rate,ceiling,actual FROM r03_subsidy_decision WHERE world_id=? AND target_tick=?",(e.world,e.tick)).fetchone()
        require(p.subsidy_per_import==0,'scenario has preexisting subsidy')
        if not row:return p
        require(row[2] is None and p.import_limit<=max_imports and p.import_limit*row[0]<=row[1],'unfunded subsidy exposure')
        return replace(p,subsidy_per_import=row[0])
    def queue(db,k,id,realm,kind,tick,phase,cause,payload):
        k.enqueue(db,Envelope('w',id,id,realm,kind,'1',tick,phase,0,cause,payload))
    def observe_claim(db,e,actor,claim):
        vis=access(db,e.world,actor,claim,e.tick)
        deny(vis and db.execute("SELECT 1 FROM character WHERE world_id=? AND character_id=? AND life_status='ALIVE'",(e.world,actor)).fetchone(),'NO_AUTHORIZED_OBSERVATION')
        oid='obs-'+e.command
        db.execute("INSERT INTO actor_observation VALUES(?,?,?,?,?,?,NULL)",(e.world,oid,e.tick,vis,actor,claim))
        db.execute("INSERT INTO memory VALUES(?,?,?,?,?,?)",(e.world,'m-'+oid,e.tick,50,actor,oid))
        return oid
    def publish(db,e,k):
        row=db.execute("SELECT source_ref,source_realm FROM domain_fact WHERE world_id=? AND fact_id=?",(e.world,e.cause)).fetchone()
        deny(row and row[1]=='MM','NO_ECONOMIC_FACT')
        fact=json.loads(row[0]); deny(fact['event']=='EnergyOutputObserved' and fact['source']['period']==e.payload['period'],'WRONG_EVIDENCE')
        pid='diagnostic-'+str(e.payload['period']); rid='recipient-'+pid
        db.execute("INSERT INTO publication VALUES(?,?,?,'RESTRICTED')",(e.world,pid,e.tick))
        db.execute("INSERT INTO information_claim VALUES(?,?,'REPORT',NULL,?,?,?)",
                   (e.world,pid,canonical({'kind':'TEST_SECTOR_REPORT','sector':'energy','severity':fact['source']['severity']}),pid,e.cause))
        db.execute("INSERT INTO information_recipient VALUES(?,?,'CHARACTER',?,NULL,NULL,NULL,NULL)",(e.world,rid,minister.actor))
        db.execute("INSERT INTO access_grant VALUES(?,?,?,NULL,?,?,?)",(e.world,'grant-'+pid,e.tick,canonical({'kind':'CLAIM_READ'}),pid,rid))
        queue(db,k,'read-'+pid,'MO','ReadMinisterReport',e.tick+1,'DUE_AUTHORITY',e.cause,{'claim':pid})
    def minister_read(db,e,k):
        oid=observe_claim(db,e,minister.actor,e.payload['claim'])
        queue(db,k,'assess-'+e.command,'CA','Assess',e.tick,'AUTONOMOUS_INTENT',e.cause,{'actor':minister.actor,'observation':oid})
    def on_transmit(db,e,k,pid,recipient):
        require(recipient==executive.actor,'unexpected routing')
        queue(db,k,'read-'+pid,'MO','ReadExecutiveReport',e.tick+1,'DUE_AUTHORITY',e.cause,{'claim':pid})
    def executive_read(db,e,k):
        oid=observe_claim(db,e,executive.actor,e.payload['claim'])
        queue(db,k,'decide-'+e.command,'PF','DecideFuelSubsidy',e.tick,'AUTONOMOUS_INTENT',e.cause,{'observation':oid})
    def decide(db,e,k):
        row=db.execute("""SELECT o.claim_claim_id,c.source_ref,c.source_fact_id,o.observed_at FROM actor_observation o
         JOIN information_claim c ON c.world_id=o.world_id AND c.claim_id=o.claim_claim_id
         WHERE o.world_id=? AND o.observation_id=? AND o.character_030_character_id=? AND o.observed_at<=?""",
         (e.world,e.payload['observation'],executive.actor,e.tick)).fetchone()
        deny(row and row[2]==e.cause and access(db,e.world,executive.actor,row[0],row[3]),'NO_EXECUTIVE_REPORT')
        data=json.loads(row[1]); deny(data.get('kind')=='TEST_SECTOR_REPORT' and data.get('sector')=='energy' and data.get('severity',0)>=80,'NO_QUALIFYING_CRISIS')
        source=db.execute("SELECT source_realm,source_ref FROM domain_fact WHERE world_id=? AND fact_id=?",(e.world,e.cause)).fetchone()
        deny(source and source[0]=='CA' and json.loads(source[1]).get('event')=='AdministrativeAssessment','NO_MINISTERIAL_ASSESSMENT')
        authority.check(db,e.world,replace(executive,amount=ceiling,currency='TEST'))
        deny(e.tick<21+len(policies),'NO_REMAINING_PERIOD')
        budget=db.execute("""SELECT a."limit" FROM appropriation a JOIN enacted_act l ON l.world_id=a.world_id
          AND l.act_id=a.enacted_act_088_act_id AND l.version=a.enacted_act_088_version
          WHERE a.world_id=? AND a.appropriation_id='fuel-response' AND a.currency='TEST'
          AND a.valid_interval_from<=? AND (a.valid_interval_to IS NULL OR a.valid_interval_to>?)
          AND l.status='EFFECTIVE' AND l.effective_at<=?""",(e.world,e.tick,e.tick,e.tick)).fetchone()
        deny(budget,'NO_ACTIVE_APPROPRIATION')
        used=sum(cents(v) for v, in db.execute("SELECT amount FROM commitment WHERE world_id=? AND appropriation_089_appropriation_id='fuel-response' AND status IN ('RESERVED','PARTLY_PAID','SETTLED')",(e.world,)))
        deny(cents(budget[0])-used>=ceiling,'BUDGET_INSUFFICIENT')
        deny(not db.execute("SELECT 1 FROM r03_subsidy_decision WHERE world_id=? AND target_tick=?",(e.world,e.tick)).fetchone(),'DUPLICATE_INTERVENTION')
        cid='subsidy-'+e.command
        db.execute("INSERT INTO commitment VALUES(?,?,?,'RESERVED','fuel-response',NULL)",(e.world,cid,amount(ceiling)))
        db.execute("INSERT INTO r03_subsidy_decision VALUES(?,?,?,?,?,?,?,NULL)",(e.world,e.tick,e.command,e.payload['observation'],cid,rate,ceiling))
    def one(p,key): return set(p)=={key} and type(p[key]) is str and bool(p[key])
    for realm,kind,valid,handler in [
        ('MO','PublishEnergyReport',lambda p:set(p)=={'period'} and type(p['period']) is int,publish),
        ('MO','ReadMinisterReport',lambda p:one(p,'claim'),minister_read),
        ('MO','ReadExecutiveReport',lambda p:one(p,'claim'),executive_read),
        ('PF','DecideFuelSubsidy',lambda p:one(p,'observation'),decide)]:
        k.registry.register(realm,kind,'1',valid,handler)
    Government(authority,[Portfolio(minister,'energy',executive.actor,40,80)],kernel=k,on_transmit=on_transmit)
    return economy(startups,vacancies,preferences,policies,demand,kernel=k,policy_provider=policy,period_hook=hook)
