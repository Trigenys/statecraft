"""Research-only voluntary civic participation and association petition.
No real political targeting, public-order law, strike or election model.
"""
from dataclasses import dataclass
import json
from runtime_reference import require,Rejected,canonical,Envelope,fingerprint

DDL="""
CREATE TABLE r03_civic_ballot(
 world_id TEXT NOT NULL, organization_id TEXT NOT NULL, period INTEGER NOT NULL,
 actor TEXT NOT NULL, membership_period TEXT NOT NULL, appraisal_fact TEXT NOT NULL,
 choice TEXT NOT NULL CHECK(choice IN ('SUPPORT','ABSTAIN')),
 PRIMARY KEY(world_id,organization_id,period,actor),
 FOREIGN KEY(world_id,organization_id,actor,membership_period) REFERENCES organization_membership(world_id,organization_id,character_id,period_id),
 FOREIGN KEY(world_id,appraisal_fact) REFERENCES r03_civic_appraisal(world_id,appraisal_fact)
) STRICT;
CREATE TABLE r03_collective_review(
 world_id TEXT NOT NULL, organization_id TEXT NOT NULL, period INTEGER NOT NULL, decision_id TEXT NOT NULL,
 eligible INTEGER NOT NULL CHECK(eligible>=0), supporters INTEGER NOT NULL CHECK(supporters>=0 AND supporters<=eligible),
 reason TEXT NOT NULL CHECK(reason IN ('ACCEPTED','QUORUM','EXISTING_DEMAND','CAPACITY','INACTIVE')),
 demand_id TEXT, PRIMARY KEY(world_id,organization_id,period),
 UNIQUE(world_id,decision_id), UNIQUE(world_id,demand_id),
 FOREIGN KEY(world_id,organization_id) REFERENCES organization(world_id,organization_id),
 FOREIGN KEY(world_id,decision_id) REFERENCES organization_decision(world_id,decision_id),
 FOREIGN KEY(world_id,demand_id) REFERENCES collective_demand(world_id,demand_id),
 CHECK((reason='ACCEPTED' AND demand_id IS NOT NULL) OR (reason!='ACCEPTED' AND demand_id IS NULL))
) STRICT;
CREATE TABLE r03_petition_delivery(
 world_id TEXT NOT NULL, demand_id TEXT NOT NULL, case_id TEXT NOT NULL, fact_id TEXT NOT NULL,
 PRIMARY KEY(world_id,demand_id), UNIQUE(world_id,case_id),
 FOREIGN KEY(world_id,demand_id) REFERENCES collective_demand(world_id,demand_id),
 FOREIGN KEY(world_id,case_id) REFERENCES "case"(world_id,case_id),
 FOREIGN KEY(world_id,fact_id) REFERENCES domain_fact(world_id,fact_id)
) STRICT;
"""
@dataclass(frozen=True)
class Association:
    id:str
    quorum:int
    capacity:int  # max number of distinct supporting signatures processed per petition
    lifetime:int

def deny(ok,reason):
    if not ok: raise Rejected(reason)

def install(k,organizations,consent,on_receive=None):
    specs={x.id:x for x in organizations}
    require(len(specs)==len(organizations) and all(type(x.id) is str and x.id and type(x.quorum) is int and x.quorum>0 and type(x.capacity) is int and x.capacity>=0 and type(x.lifetime) is int and x.lifetime>0 for x in organizations),'invalid association')
    require(all(type(v) is bool and org in specs for (org,actor),v in consent.items()),'invalid consent')
    def live_members(db,world,org,tick):
        rows=db.execute("""SELECT m.character_id,m.period_id FROM organization_membership m
          JOIN character c ON c.world_id=m.world_id AND c.character_id=m.character_id AND c.life_status='ALIVE'
          WHERE m.world_id=? AND m.organization_id=? AND m.status='ACTIVE' AND m.valid_interval_from<=?
          AND (m.valid_interval_to IS NULL OR m.valid_interval_to>?) ORDER BY m.character_id,m.period_id""",(world,org,tick,tick)).fetchall()
        require(len({actor for actor,_ in rows})==len(rows),'overlapping membership')
        return dict(rows)
    def queue(db,k,e,id,realm,kind,tick,phase,payload,cause=None,priority=0):
        k.enqueue(db,Envelope(e.world,id,id,realm,kind,'1',tick,phase,priority,cause,payload))
    def after_appraisal(db,e,k,fid):
        actor=e.payload['actor']
        for org in sorted(specs):
            if actor not in live_members(db,e.world,org,e.tick):continue
            suffix=fingerprint(dict(world=e.world,org=org,tick=e.tick))
            queue(db,k,e,'ballot-'+suffix+'-'+actor,'CA','ExpressPetitionChoice',e.tick,'OWNER_EXECUTION',{'organization':org,'actor':actor},fid)
            sid='review-'+suffix
            if not db.execute("SELECT 1 FROM scheduled_event WHERE world_id=? AND schedule_id=?",(e.world,sid)).fetchone():
                queue(db,k,e,sid,'SO','ReviewPetition',e.tick,'OWNER_EXECUTION',{'organization':org},priority=10)
    def vote(db,e,k):
        org=e.payload['organization']; actor=e.payload['actor']
        members=live_members(db,e.world,org,e.tick)
        deny(actor in members,'NOT_ACTIVE_MEMBER')
        row=db.execute("""SELECT a.trust_after,f.recorded_at FROM r03_civic_appraisal a JOIN domain_fact f
          ON f.world_id=a.world_id AND f.fact_id=a.appraisal_fact WHERE a.world_id=? AND a.actor=? AND a.appraisal_fact=?""",(e.world,actor,e.cause)).fetchone()
        deny(row and row[1]==e.tick,'NO_CURRENT_OBSERVED_APPRAISAL')
        deny(not db.execute("SELECT 1 FROM r03_civic_ballot WHERE world_id=? AND organization_id=? AND period=? AND actor=?",(e.world,org,e.tick,actor)).fetchone(),'ALREADY_EXPRESSED')
        # Voluntary configured consent is independent of dissatisfaction. A vote is not inferred by the organization.
        choice='SUPPORT' if consent.get((org,actor),False) and row[0]<=48 else 'ABSTAIN'
        db.execute("INSERT INTO r03_civic_ballot VALUES(?,?,?,?,?,?,?)",(e.world,org,e.tick,actor,members[actor],e.cause,choice))
    def review(db,e,k):
        org=e.payload['organization']; spec=specs[org]
        deny(not db.execute("SELECT 1 FROM r03_collective_review WHERE world_id=? AND organization_id=? AND period=?",(e.world,org,e.tick)).fetchone(),'REVIEW_ALREADY_DONE')
        members=live_members(db,e.world,org,e.tick)
        ballots=db.execute("SELECT actor,membership_period FROM r03_civic_ballot WHERE world_id=? AND organization_id=? AND period=? AND choice='SUPPORT'",(e.world,org,e.tick)).fetchall()
        supporters=sum(1 for actor,period in ballots if members.get(actor)==period)
        active=db.execute("SELECT status FROM organization WHERE world_id=? AND organization_id=?",(e.world,org)).fetchone()
        exists=db.execute("SELECT 1 FROM collective_demand WHERE world_id=? AND organization_129_organization_id=? AND status='OPEN'",(e.world,org)).fetchone()
        reason='INACTIVE' if active!=('ACTIVE',) else 'EXISTING_DEMAND' if exists else 'QUORUM' if supporters<spec.quorum or supporters*2<=len(members) else 'CAPACITY' if supporters>spec.capacity else 'ACCEPTED'
        did='decision-'+e.command; demand='demand-'+e.command if reason=='ACCEPTED' else None
        db.execute("INSERT INTO organization_decision VALUES(?,?,'COLLECTIVE_DEMAND',?,?,?)",(e.world,did,'ACCEPTED' if demand else 'REFUSED',e.tick,org))
        if demand:
            db.execute("INSERT INTO collective_demand VALUES(?,?,'OPEN',?,?)",(e.world,demand,e.tick+spec.lifetime,org))
        db.execute("INSERT INTO r03_collective_review VALUES(?,?,?,?,?,?,?,?)",(e.world,org,e.tick,did,len(members),supporters,reason,demand))
        if demand:
            fid='petition-'+e.command
            seq=db.execute("SELECT coalesce(max(commit_sequence),0)+1 FROM domain_fact WHERE world_id=?",(e.world,)).fetchone()[0]
            db.execute("INSERT INTO domain_fact VALUES(?,?,'SO',?,?,?,NULL,NULL,?)",(e.world,fid,canonical({'event':'PetitionAdopted','demand':demand,'decision':did,'command':e.command,'topic':'PUBLIC_SERVICE_AFFORDABILITY','supporters':supporters}),e.tick,e.tick,seq))
            # Retain exact observed inputs, not private trust or individual ballots in the petition.
            for actor,period in ballots:
                if members.get(actor)!=period:continue
                fact=db.execute("SELECT appraisal_fact FROM r03_civic_ballot WHERE world_id=? AND organization_id=? AND period=? AND actor=?",(e.world,org,e.tick,actor)).fetchone()[0]
                db.execute("INSERT INTO causal_link VALUES(?,?,?,'EXPRESSED_SUPPORT',NULL,NULL,NULL)",(e.world,fact,fid))
            queue(db,k,e,'deliver-'+demand,'PA','ReceivePetition',e.tick+1,'OWNER_EXECUTION',{'demand':demand},fid)
            queue(db,k,e,'expire-'+demand,'SO','ExpirePetition',e.tick+spec.lifetime,'DUE_AUTHORITY',{'demand':demand},fid)
    def verify_demand(db,e):
        demand=e.payload['demand']
        row=db.execute("SELECT status,expires_at FROM collective_demand WHERE world_id=? AND demand_id=?",(e.world,demand)).fetchone()
        f=db.execute("SELECT source_realm,source_ref FROM domain_fact WHERE world_id=? AND fact_id=?",(e.world,e.cause)).fetchone()
        deny(row and f and f[0]=='SO' and json.loads(f[1]).get('event')=='PetitionAdopted' and json.loads(f[1]).get('demand')==demand,'NO_ADOPTED_PETITION')
        return demand,row
    def receive(db,e,k):
        demand,row=verify_demand(db,e)
        deny(row[0]=='OPEN' and e.tick<row[1],'DEMAND_NOT_OPEN')
        deny(not db.execute("SELECT 1 FROM r03_petition_delivery WHERE world_id=? AND demand_id=?",(e.world,demand)).fetchone(),'ALREADY_RECEIVED')
        cid='case-'+demand
        db.execute("INSERT INTO \"case\" VALUES(?,?,'SERVICE_REQUEST','OPEN',?)",(e.world,cid,e.tick))
        db.execute("INSERT INTO r03_petition_delivery VALUES(?,?,?,?)",(e.world,demand,cid,e.cause))
        if on_receive is not None: on_receive(db,e,k,demand)
    def expire(db,e,k):
        demand,row=verify_demand(db,e)
        deny(row[0]=='OPEN' and row[1]==e.tick,'NOT_DUE')
        db.execute("UPDATE collective_demand SET status='EXPIRED' WHERE world_id=? AND demand_id=?",(e.world,demand))
    def fields(p,keys):return set(p)==set(keys) and all(type(v) is str and v for v in p.values())
    for realm,kind,valid,handler in [
        ('CA','ExpressPetitionChoice',lambda p:fields(p,('organization','actor')) and p['organization'] in specs,vote),
        ('SO','ReviewPetition',lambda p:fields(p,('organization',)) and p['organization'] in specs,review),
        ('PA','ReceivePetition',lambda p:fields(p,('demand',)),receive),
        ('SO','ExpirePetition',lambda p:fields(p,('demand',)),expire)]:
        k.registry.register(realm,kind,'1',valid,handler)
    return after_appraisal
