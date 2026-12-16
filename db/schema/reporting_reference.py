"""MO reference: delayed multi-channel claims and audience-scoped projections.
Existing publications, claims, grants and observations are the only persisted information owners.
Routes are trusted scenario configuration, not national law or caller credentials.
"""
from dataclasses import dataclass
import json
from runtime_reference import Registry,Kernel,Envelope,Rejected,require,canonical,fingerprint
from qualify_transactions import access
CHANNELS=frozenset(('administrative','statistical','security','media','citizen','parliamentary_judicial','economic','diplomatic','presidential_direct','emergency'))
@dataclass(frozen=True)
class Route:
    id:str
    channel:str
    author:str
    sector:str
    recipients:tuple
    delay:int
    reliability:int
    bias:int
    public:bool=False
    appraisal:bool=False
    incentives:bool=False
    patron:str|None=None
    verification:bool=False

def deny(ok,reason):
    if not ok:raise Rejected(reason)

def appraise(severity,bias,confidence,urgency,stress,service,integrity,traits):
    # Bounded deterministic design hypothesis, not a validated psychological model.
    # Integrity attenuates scenario incentive bias; stress and neuroticism alter
    # appraisal, conscientiousness influences expressed certainty.
    clamp=lambda v:max(0,min(100,v))
    pressure=(stress+traits['neuroticism']-100)//5
    incentive=bias*(100-integrity)//100 if bias>=0 else -(abs(bias)*(100-integrity)//100)
    concern=(service-50)//10
    reported=clamp(severity+incentive+pressure+concern)
    certainty=clamp(confidence+(traits['conscientiousness']-50)//5-stress//10)
    priority=clamp(urgency+pressure+concern)
    return reported,certainty,priority

class Reporting:
    def __init__(self,routes,kernel=None):
        self.routes={r.id:r for r in routes}
        require(len(self.routes)==len(routes),'duplicate route')
        for r in routes:
            require(r.id and r.author and r.sector and r.channel in CHANNELS and type(r.delay) is int and 1<=r.delay<=365 and type(r.reliability) is int and 0<=r.reliability<=100 and type(r.bias) is int and -100<=r.bias<=100,'invalid route')
            require(type(r.public) is bool and type(r.appraisal) is bool and type(r.recipients) is tuple and len(set(r.recipients))==len(r.recipients) and (r.public or r.recipients),'invalid audience')
        for r in routes:
            require(type(r.incentives) is bool and type(r.verification) is bool and (r.patron is None or type(r.patron) is str and r.patron!=r.author),'invalid incentive configuration')
            require(not r.incentives or r.appraisal,'incentives require profile')
        self.kernel=kernel or Kernel(Registry())
        self.kernel.registry.register('MO','PublishChannelReport','1',self.valid,self.publish)
        self.kernel.registry.register('MO','ReadChannelReport','1',lambda p:set(p)=={'actor','claim'} and all(type(v) is str and v for v in p.values()),self.read)
    @staticmethod
    def valid(p):
        return set(p)=={'route','observation','incident','urgency','correction'} and all(type(p[k]) is str and p[k] for k in ('route','observation','incident')) and type(p['urgency']) is int and 0<=p['urgency']<=100 and (p['correction'] is None or type(p['correction']) is str and bool(p['correction']))
    def observed(self,db,world,actor,oid,tick):
        row=db.execute("""SELECT o.claim_claim_id,c.source_ref,o.observed_at FROM actor_observation o
          JOIN information_claim c ON c.world_id=o.world_id AND c.claim_id=o.claim_claim_id
          WHERE o.world_id=? AND o.observation_id=? AND o.character_030_character_id=? AND o.observed_at<=?""",(world,oid,actor,tick)).fetchone()
        deny(row and access(db,world,actor,row[0],row[2]),'NO_AUTHORIZED_SOURCE')
        try:data=json.loads(row[1])
        except (ValueError,TypeError):raise Rejected('BAD_SOURCE')
        deny(type(data) is dict and data.get('kind')=='TEST_SECTOR_REPORT' and type(data.get('severity')) is int and 0<=data['severity']<=100,'BAD_SOURCE')
        return row[0],data,row[2]
    def enqueue(self,db,world,id,route,observation,incident,urgency,correction=None):
        require(db.in_transaction,'owner transaction required')
        r=self.routes.get(route);deny(r,'UNKNOWN_ROUTE')
        tick=self.kernel.clock(db,world)[0]
        self.observed(db,world,r.author,observation,tick)
        self.kernel.enqueue(db,Envelope(world,id,id,'MO','PublishChannelReport','1',tick+r.delay,'PUBLICATION_OBSERVATION',0,None,dict(route=route,observation=observation,incident=incident,urgency=urgency,correction=correction)))
    def alive(self,db,world,actor):
        return db.execute("SELECT 1 FROM character WHERE world_id=? AND character_id=? AND life_status='ALIVE'",(world,actor)).fetchone()
    def appraisal(self,db,world,actor,severity,base_bias,base_confidence,urgency,route=None,tick=None):
        # Existing CA owner: read only. Traits do not establish honesty or accuracy.
        p=db.execute("SELECT stress,public_service_priority,procedural_integrity_priority FROM character_psychology WHERE world_id=? AND character_id=?",(world,actor)).fetchone()
        traits=dict(db.execute("SELECT dimension,value FROM character_trait_state WHERE world_id=? AND character_id=?",(world,actor)))
        deny(p and set(traits)=={'openness','conscientiousness','extraversion','agreeableness','neuroticism'},'NO_COMPLETE_PROFILE')
        stress,service,integrity=p
        if route is not None and route.incentives:
            # Read-only existing goals and directed relationship. Synthetic utility
            # adjustment, not a claim that ambition or loyalty implies deception.
            goals={x[0] for x in db.execute("SELECT kind FROM career_goal WHERE world_id=? AND character_142_character_id=? AND status='ACTIVE'",(world,actor))}
            priorities=dict(db.execute("SELECT kind,MAX(priority) FROM goal WHERE world_id=? AND character_022_character_id=? AND status='ACTIVE' GROUP BY kind",(world,actor)))
            trust=50
            if route.patron:
                row=db.execute("SELECT base_trust FROM relationship WHERE world_id=? AND observer_id=? AND subject_id=? AND created_at<=?",(world,actor,route.patron,tick)).fetchone()
                if row:trust=row[0]
            pressure=(15 if 'ENTER_POLITICS' in goals else 0)+max(0,min(100,priorities.get('POLITICAL_ENTRY',0)))//10+max(0,trust-50)//5
            service_offset=(10 if 'SERVE_LOCAL_COMMUNITY' in goals else 0)+max(0,min(100,priorities.get('PUBLIC_SERVICE',0)))//10
            # The direction of distortion is configured per channel; private
            # goals change its magnitude, not the underlying observed fact.
            direction=1 if base_bias>0 else -1 if base_bias<0 else 0
            base_bias=max(-100,min(100,base_bias+direction*(pressure-service_offset)))
        return appraise(severity,base_bias,base_confidence,urgency,stress,service,integrity,traits)
    def publish(self,db,e,k):
        r=self.routes.get(e.payload['route']);deny(r and self.alive(db,e.world,r.author),'AUTHOR_UNAVAILABLE')
        src,data,at=self.observed(db,e.world,r.author,e.payload['observation'],e.tick)
        deny(data['sector']==r.sector,'OUTSIDE_CHANNEL_SCOPE')
        old=e.payload['correction']
        if old is not None:
            row=db.execute("SELECT source_ref FROM information_claim WHERE world_id=? AND claim_id=?",(e.world,old)).fetchone()
            deny(row,'UNKNOWN_CORRECTION')
            previous=json.loads(row[0])
            deny(previous.get('kind')=='CHANNEL_REPORT' and previous.get('author')==r.author and previous.get('route')==r.id and previous.get('incident')==e.payload['incident'],'CORRECTION_SCOPE')
        pid='channel-'+e.command
        # Only the report is exposed: never expose hidden traits, objective severity
        # or source observation IDs to a recipient.
        severity,confidence,urgency=(max(0,min(100,data['severity']+r.bias)),r.reliability,e.payload['urgency'])
        if r.appraisal:
            severity,confidence,urgency=self.appraisal(db,e.world,r.author,data['severity'],r.bias,r.reliability,e.payload['urgency'],r,e.tick)
        payload=dict(kind='CHANNEL_REPORT',channel=r.channel,route=r.id,author=r.author,sector=r.sector,incident=e.payload['incident'],severity=severity,confidence=confidence,urgency=urgency,observed_at=at,correction=old)
        if r.verification:
            # Compare only reports actually observed by this independent author.
            seen=[x for x in self.inbox(db,e.world,r.author,e.tick) if x['incident']==e.payload['incident'] and x['sector']==r.sector and x['author']!=r.author and not x['superseded']]
            deny(seen,'NO_INDEPENDENT_REPORT_TO_REVIEW')
            # No verdict about intent or objective truth: comparison of evidence.
            payload['review']={'count':len(seen),'observed_range':[min(x['severity'] for x in seen),max(x['severity'] for x in seen)],'difference':max(abs(severity-x['severity']) for x in seen)}
        db.execute("INSERT INTO publication VALUES(?,?,?,?)",(e.world,pid,e.tick,'PUBLIC' if r.public else 'RESTRICTED'))
        db.execute("INSERT INTO information_claim VALUES(?,?,'REPORT',NULL,?,?,NULL)",(e.world,pid,canonical(payload),pid))
        for actor in sorted(r.recipients):
            deny(self.alive(db,e.world,actor),'RECIPIENT_UNAVAILABLE')
            # Recipient identity belongs to MO, not to an individual report.
            row=db.execute("SELECT recipient_id FROM information_recipient WHERE world_id=? AND kind='CHARACTER' AND alt_character_character_id=?",(e.world,actor)).fetchone()
            rid=row[0] if row else 'recipient-'+fingerprint([e.world,actor])
            if not row:
                db.execute("INSERT INTO information_recipient VALUES(?,?,'CHARACTER',?,NULL,NULL,NULL,NULL)",(e.world,rid,actor))
            delivery=fingerprint([pid,actor])
            db.execute("INSERT INTO access_grant VALUES(?,?,?,NULL,?,?,?)",(e.world,'grant-'+delivery,e.tick,canonical({'kind':'CLAIM_READ'}),pid,rid))
            oid='read-'+delivery
            k.enqueue(db,Envelope(e.world,oid,oid,'MO','ReadChannelReport','1',e.tick+1,'DUE_AUTHORITY',0,None,{'actor':actor,'claim':pid}))
    def read(self,db,e,k):
        actor=e.payload['actor'];claim=e.payload['claim']
        vis=access(db,e.world,actor,claim,e.tick)
        deny(vis and self.alive(db,e.world,actor),'NO_AUTHORIZED_OBSERVATION')
        oid='obs-'+fingerprint([actor,claim])
        if db.execute("SELECT 1 FROM actor_observation WHERE world_id=? AND observation_id=?",(e.world,oid)).fetchone():return
        db.execute("INSERT INTO actor_observation VALUES(?,?,?,?,?,?,NULL)",(e.world,oid,e.tick,vis,actor,claim))
        db.execute("INSERT INTO memory VALUES(?,?,?,?,?,?)",(e.world,'m-'+oid,e.tick,50,actor,oid))
    def inbox(self,db,world,actor,tick):
        require(type(tick) is int and 0<=tick<=self.kernel.clock(db,world)[0],'future inbox')
        rows=db.execute("""SELECT c.claim_id,c.source_ref,o.observed_at,p.published_at FROM actor_observation o
          JOIN information_claim c ON c.world_id=o.world_id AND c.claim_id=o.claim_claim_id
          JOIN publication p ON p.world_id=c.world_id AND p.publication_id=c.publication_123_publication_id
          WHERE o.world_id=? AND o.character_030_character_id=? AND o.observed_at<=? ORDER BY o.observed_at,c.claim_id""",(world,actor,tick)).fetchall()
        out={}
        for cid,raw,seen,pub in rows:
            if not access(db,world,actor,cid,seen):continue
            try:data=json.loads(raw)
            except (TypeError,ValueError):continue
            if type(data) is not dict or data.get('kind')!='CHANNEL_REPORT':continue
            out[cid]=dict(id=cid,seen=seen,published=pub,age=tick-data['observed_at'],**data)
        # Corrections only supersede reports visible to this observer.
        superseded={x['correction'] for x in out.values() if x['correction'] in out}
        for cid,x in out.items():
            x['superseded']=cid in superseded
            if x['correction'] not in out:x['correction']=None
        return sorted(out.values(),key=lambda x:(-x['urgency'],x['seen'],x['id']))
    def dossier(self,db,world,actor,tick,incident):
        rows=[r for r in self.inbox(db,world,actor,tick) if r['incident']==incident and not r['superseded']]
        # Preserve contradictions; confidence is declared, not probability.
        return dict(reports=rows,channels=sorted({r['channel'] for r in rows}),severity_range=[min(r['severity'] for r in rows),max(r['severity'] for r in rows)] if rows else None)
    def provenance(self,db,world,actor,tick):
        from prov.model import ProvDocument
        doc=ProvDocument();doc.add_namespace('sc','https://statecraft.invalid/report/')
        rows=self.inbox(db,world,actor,tick)
        ids={r['id']:'sc:r'+fingerprint(r['id']) for r in rows}
        for r in rows:
            entity=ids[r['id']];author='sc:a'+fingerprint(r['author'])
            doc.entity(entity,{'sc:channel':r['channel']})
            doc.agent(author);doc.wasAttributedTo(entity,author)
            if r['correction'] in ids:doc.wasDerivedFrom(entity,ids[r['correction']])
        return doc.serialize(format='json')
