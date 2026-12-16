"""Research-only institutional dialogue: scoped response, negotiated reporting commitment,
actual delivery, independent verification and missed deadline. No invented policy effects.
"""
import json
from runtime_reference import require,Rejected,canonical,Envelope
from qualify_transactions import access

DDL="""
CREATE TABLE r03_dialogue(
 world_id TEXT NOT NULL, demand_id TEXT NOT NULL, offer_kind TEXT NOT NULL CHECK(offer_kind IN ('FULL','COUNTER','REFUSE')),
 status TEXT NOT NULL CHECK(status IN ('OFFERED','ACCEPTED','DECLINED','REFUSED','FULFILLED','BREACHED')),
 offer_fact TEXT NOT NULL, due INTEGER NOT NULL, task_id TEXT, proof_fact TEXT,
 PRIMARY KEY(world_id,demand_id), UNIQUE(world_id,task_id),
 FOREIGN KEY(world_id,demand_id) REFERENCES collective_demand(world_id,demand_id),
 FOREIGN KEY(world_id,offer_fact) REFERENCES domain_fact(world_id,fact_id),
 FOREIGN KEY(world_id,task_id) REFERENCES task(world_id,task_id),
 FOREIGN KEY(world_id,proof_fact) REFERENCES domain_fact(world_id,fact_id)
) STRICT;
"""
def deny(ok,reason):
    if not ok: raise Rejected(reason)

def install(k,authority,request,offer_kind,acceptance,deliver,on_verified=None):
    require(offer_kind in ('FULL','COUNTER','REFUSE') and type(deliver) is bool
            and all(type(v) is bool for v in acceptance.values()),'invalid dialogue configuration')
    def queue(db,e,k,id,realm,kind,tick,phase,demand,cause):
        k.enqueue(db,Envelope(e.world,id,id,realm,kind,'1',tick,phase,0,cause,{'demand':demand}))
    def after_receive(db,e,k,demand):
        queue(db,e,k,'offer-'+demand,'PA','OfferDialogue',e.tick,'PUBLICATION_OBSERVATION',demand,e.cause)
    def fact(db,e,kind,data):
        fid='fact-'+e.command
        seq=db.execute("SELECT coalesce(max(commit_sequence),0)+1 FROM domain_fact WHERE world_id=?",(e.world,)).fetchone()[0]
        db.execute("INSERT INTO domain_fact VALUES(?,?,?,?,?,?,NULL,NULL,?)",(e.world,fid,e.realm,canonical({'event':kind,'command':e.command,**data}),e.tick,e.tick,seq))
        if e.cause: db.execute("INSERT INTO causal_link VALUES(?,?,?,'DIALOGUE_CAUSE',NULL,NULL,NULL)",(e.world,e.cause,fid))
        return fid
    def petition(db,e):
        row=db.execute("""SELECT d.status,d.expires_at,d.organization_129_organization_id,p.case_id,p.fact_id
         FROM collective_demand d JOIN r03_petition_delivery p ON p.world_id=d.world_id AND p.demand_id=d.demand_id
         JOIN "case" c ON c.world_id=p.world_id AND c.case_id=p.case_id AND c.status='OPEN'
         WHERE d.world_id=? AND d.demand_id=?""",(e.world,e.payload['demand'])).fetchone()
        deny(row and row[0]=='OPEN' and e.tick<row[1],'PETITION_NOT_OPEN')
        return row
    def record(db,e):
        row=db.execute("SELECT offer_kind,status,offer_fact,due,task_id,proof_fact FROM r03_dialogue WHERE world_id=? AND demand_id=?",(e.world,e.payload['demand'])).fetchone()
        deny(row,'NO_DIALOGUE')
        return row
    def offer(db,e,k):
        demand=e.payload['demand']; row=petition(db,e)
        deny(row[4]==e.cause and e.tick+3<row[1],'INVALID_OFFER_WINDOW')
        authority.check(db,e.world,request)
        deny(not db.execute("SELECT 1 FROM r03_dialogue WHERE world_id=? AND demand_id=?",(e.world,demand)).fetchone(),'OFFER_EXISTS')
        reason={'FULL':'PUBLISH_PRICE_AND_SHORTAGE_REPORT','COUNTER':'PUBLISH_PRICE_REPORT_ONLY','REFUSE':'NO_REPORT_COMMITMENT'}[offer_kind]
        fid=fact(db,e,'DialogueOffered',dict(demand=demand,kind=offer_kind,reason=reason))
        db.execute("INSERT INTO r03_dialogue VALUES(?,?,?,?,?,?,NULL,NULL)",(e.world,demand,offer_kind,'REFUSED' if offer_kind=='REFUSE' else 'OFFERED',fid,e.tick+3))
        if offer_kind!='REFUSE':queue(db,e,k,'answer-'+demand,'SO','AnswerDialogue',e.tick+1,'OWNER_EXECUTION',demand,fid)
    def answer(db,e,k):
        demand=e.payload['demand']; row=petition(db,e); kind,status,offer,due,_,_=record(db,e)
        deny(status=='OFFERED' and offer==e.cause and e.tick<due,'OFFER_NOT_PENDING')
        members=db.execute("""SELECT DISTINCT m.character_id FROM organization_membership m JOIN character c ON c.world_id=m.world_id
          AND c.character_id=m.character_id AND c.life_status='ALIVE' WHERE m.world_id=? AND m.organization_id=? AND m.status='ACTIVE'
          AND m.valid_interval_from<=? AND (m.valid_interval_to IS NULL OR m.valid_interval_to>?)""",(e.world,row[2],e.tick,e.tick)).fetchall()
        votes=sum(1 for actor, in members if acceptance.get(actor,False))
        accepted=bool(members and votes*2>len(members))
        fid=fact(db,e,'DialogueAnswered',dict(demand=demand,accepted=accepted,votes=votes,eligible=len(members)))
        if not accepted:
            db.execute("UPDATE r03_dialogue SET status='DECLINED' WHERE world_id=? AND demand_id=?",(e.world,demand))
            return
        authority.check(db,e.world,request)
        task='task-'+demand
        db.execute("INSERT INTO task VALUES(?,?,'RUNNING',?,?,NULL,NULL,'MANDATE',?,NULL,NULL,NULL,NULL)",(e.world,task,due,row[3],request.mandate))
        db.execute("UPDATE r03_dialogue SET status='ACCEPTED',task_id=? WHERE world_id=? AND demand_id=?",(task,e.world,demand))
        if deliver:queue(db,e,k,'fulfill-'+demand,'PA','DeliverDialogueReport',e.tick+1,'PUBLICATION_OBSERVATION',demand,fid)
        queue(db,e,k,'verify-'+demand,'PA','VerifyDialogue',due,'DUE_AUTHORITY',demand,fid)
    def delivery(db,e,k):
        demand=e.payload['demand']; petition(db,e); kind,status,_,due,task,proof=record(db,e)
        deny(status=='ACCEPTED' and proof is None and e.tick<due,'NO_PENDING_COMMITMENT')
        authority.check(db,e.world,request)
        source=db.execute("""SELECT fact_id,source_ref FROM domain_fact WHERE world_id=? AND source_realm='MM'
         AND json_extract(source_ref,'$.event')='PublicEconomicOutcome' AND occurred_at<=? ORDER BY occurred_at DESC,commit_sequence DESC LIMIT 1""",(e.world,e.tick)).fetchone()
        deny(source,'NO_ECONOMIC_EVIDENCE')
        actual=json.loads(source[1])['source']
        report={'period':actual['period'],'fuel_price':actual['fuel_price']}
        if kind=='FULL':report['unmet']=actual['unmet']
        fid=fact(db,e,'DialogueReportDelivered',dict(demand=demand,task=task,economic_fact=source[0],report=report))
        db.execute("INSERT INTO causal_link VALUES(?,?,?,'REPORT_EVIDENCE',NULL,NULL,NULL)",(e.world,source[0],fid))
        pid='dialogue-report-'+demand
        db.execute("INSERT INTO publication VALUES(?,?,?,'PUBLIC')",(e.world,pid,e.tick))
        db.execute("INSERT INTO information_claim VALUES(?,?,'REPORT',NULL,?,?,?)",(e.world,pid,canonical({'kind':'TEST_DIALOGUE_REPORT',**report}),pid,fid))
        db.execute("UPDATE r03_dialogue SET proof_fact=? WHERE world_id=? AND demand_id=?",(fid,e.world,demand))
    def verify(db,e,k):
        demand=e.payload['demand']; row=petition(db,e); kind,status,_,due,task,proof=record(db,e)
        deny(status=='ACCEPTED' and e.tick==due,'NO_DUE_COMMITMENT')
        deny(db.execute("SELECT status,due_at,case_078_case_id FROM task WHERE world_id=? AND task_id=?",(e.world,task)).fetchone()==('RUNNING',due,row[3]),'TASK_MISMATCH')
        verified=False
        if proof:
            f=db.execute("SELECT source_ref,occurred_at FROM domain_fact WHERE world_id=? AND fact_id=? AND source_realm='PA'",(e.world,proof)).fetchone()
            if f:
                data=json.loads(f[0])
                source=db.execute("SELECT source_ref FROM domain_fact WHERE world_id=? AND fact_id=? AND source_realm='MM'",(e.world,data.get('economic_fact'))).fetchone()
                if source:
                    actual=json.loads(source[0])['source']; expected={'period':actual['period'],'fuel_price':actual['fuel_price']}
                    if kind=='FULL':expected['unmet']=actual['unmet']
                    claim=db.execute("""SELECT c.source_ref,p.visibility,p.published_at FROM information_claim c JOIN publication p
                      ON p.world_id=c.world_id AND p.publication_id=c.publication_123_publication_id
                      WHERE c.world_id=? AND c.claim_id=? AND c.source_fact_id=?""",(e.world,'dialogue-report-'+demand,proof)).fetchone()
                    verified=(data.get('event')=='DialogueReportDelivered' and data.get('demand')==demand and data.get('task')==task
                      and data.get('report')==expected and f[1]<due and claim==(canonical({'kind':'TEST_DIALOGUE_REPORT',**expected}),'PUBLIC',f[1]))
        fid=fact(db,e,'DialogueVerified',dict(demand=demand,task=task,fulfilled=verified))
        if verified:
            db.execute("INSERT INTO causal_link VALUES(?,?,?,'VERIFIED_DELIVERY',NULL,NULL,NULL)",(e.world,proof,fid))
            db.execute("INSERT INTO task_outcome VALUES(?,?,'VERIFIED',?,?,?)",(e.world,'outcome-'+task,e.tick,task,fid))
            db.execute("UPDATE task SET status='DONE' WHERE world_id=? AND task_id=?",(e.world,task))
            db.execute("UPDATE collective_demand SET status='RESOLVED' WHERE world_id=? AND demand_id=?",(e.world,demand))
            db.execute('UPDATE "case" SET status=\'CLOSED\' WHERE world_id=? AND case_id=?',(e.world,row[3]))
        else:
            db.execute("INSERT INTO task_outcome VALUES(?,?,'REJECTED',?,?,?)",(e.world,'outcome-'+task,e.tick,task,fid))
            db.execute("UPDATE task SET status='EXPIRED' WHERE world_id=? AND task_id=?",(e.world,task))
        db.execute("UPDATE r03_dialogue SET status=? WHERE world_id=? AND demand_id=?",('FULFILLED' if verified else 'BREACHED',e.world,demand))
        if on_verified is not None: on_verified(db,e,k,fid,request.actor)
    def valid(p):return set(p)=={'demand'} and type(p['demand']) is str and bool(p['demand'])
    for realm,kind,fn in [('PA','OfferDialogue',offer),('SO','AnswerDialogue',answer),('PA','DeliverDialogueReport',delivery),('PA','VerifyDialogue',verify)]:
        k.registry.register(realm,kind,'1',valid,fn)
    return after_receive
