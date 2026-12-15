"""JA research reference: observed discrepancy, adversarial hearing, appeal and correction order.
Existing JA case_file/audit_finding/judgment and MO observation identities are reused.
No actual discipline, mandate revocation, monetary penalty or national law is asserted.
"""
import json
from dataclasses import asdict
from runtime_reference import require,Rejected,canonical,fingerprint
from qualify_transactions import access
def deny(ok,reason):
    if not ok:raise Rejected(reason)

def init(db):
    require(not db.in_transaction,'initialize before transaction')
    db.executescript("""
    CREATE TABLE IF NOT EXISTS ja_context(world TEXT,id TEXT,investigator TEXT NOT NULL,subject TEXT NOT NULL,country TEXT NOT NULL,territory TEXT NOT NULL,incident TEXT NOT NULL,sector TEXT NOT NULL,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES case_file(world_id,review_id));
    CREATE TABLE IF NOT EXISTS ja_evidence(world TEXT,id TEXT,claim TEXT NOT NULL,observation TEXT NOT NULL,actor TEXT NOT NULL,PRIMARY KEY(world,id,claim),FOREIGN KEY(world,id) REFERENCES ja_context(world,id),FOREIGN KEY(world,claim) REFERENCES information_claim(world_id,claim_id),FOREIGN KEY(world,observation,actor) REFERENCES actor_observation(world_id,observation_id,character_030_character_id));
    CREATE TABLE IF NOT EXISTS ja_response(world TEXT,id TEXT,subject TEXT NOT NULL,statement TEXT NOT NULL,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_context(world,id));
    CREATE TABLE IF NOT EXISTS ja_trial(world TEXT,id TEXT,judge TEXT NOT NULL,decision TEXT NOT NULL,deadline INTEGER NOT NULL,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_context(world,id));
    CREATE TABLE IF NOT EXISTS ja_appeal(world TEXT,id TEXT,statement TEXT NOT NULL,judge TEXT,outcome TEXT,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_trial(world,id));
    CREATE TABLE IF NOT EXISTS ja_order(world TEXT,id TEXT,actor TEXT NOT NULL,kind TEXT NOT NULL,issued INTEGER NOT NULL,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_trial(world,id));
    CREATE TABLE IF NOT EXISTS ja_compliance(world TEXT,id TEXT,notified INTEGER NOT NULL,deadline INTEGER NOT NULL,rule TEXT NOT NULL,version TEXT NOT NULL,fulfilled TEXT,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_order(world,id),FOREIGN KEY(world,rule,version) REFERENCES rule_version(world_id,rule_id,version));
    CREATE TABLE IF NOT EXISTS ja_breach(world TEXT,id TEXT,original TEXT NOT NULL,mandate TEXT NOT NULL,PRIMARY KEY(world,id),UNIQUE(world,original),FOREIGN KEY(world,id) REFERENCES ja_context(world,id),FOREIGN KEY(world,original) REFERENCES ja_compliance(world,id),FOREIGN KEY(world,mandate) REFERENCES mandate(world_id,mandate_id));
    CREATE TABLE IF NOT EXISTS ja_suspension(world TEXT,id TEXT,mandate TEXT NOT NULL,fact TEXT NOT NULL,PRIMARY KEY(world,id),UNIQUE(world,fact),FOREIGN KEY(world,id) REFERENCES ja_breach(world,id),FOREIGN KEY(world,mandate) REFERENCES mandate(world_id,mandate_id),FOREIGN KEY(world,fact) REFERENCES domain_fact(world_id,fact_id));
    """)
def tick(db,world):
    require(db.in_transaction,'owner transaction required')
    row=db.execute('SELECT logical_time FROM world_session WHERE world_id=?',(world,)).fetchone()
    deny(row,'UNKNOWN_WORLD')
    return row[0]
def gate(db,a,w,q,action,scope=None):
    deny(q.action==action,'WRONG_ACTION')
    d=a.check(db,w,q)
    if scope:deny((q.country,q.territory)==scope,'WRONG_CASE_SCOPE')
    return d
def claim(db,w,actor,oid,now):
    row=db.execute("""SELECT o.claim_claim_id,c.source_ref,o.observed_at FROM actor_observation o
      JOIN information_claim c ON c.world_id=o.world_id AND c.claim_id=o.claim_claim_id
      WHERE o.world_id=? AND o.observation_id=? AND o.character_030_character_id=? AND o.observed_at<=?""",(w,oid,actor,now)).fetchone()
    deny(row and access(db,w,actor,row[0],row[2]),'UNOBSERVED_EVIDENCE')
    try:d=json.loads(row[1])
    except (TypeError,ValueError):raise Rejected('INVALID_EVIDENCE')
    deny(type(d) is dict and d.get('kind')=='CHANNEL_REPORT' and type(d.get('severity')) is int and 0<=d['severity']<=100 and all(type(d.get(k)) is str and d[k] for k in ('author','incident','sector')),'INVALID_EVIDENCE')
    return row[0],d
def context(db,w,id):
    row=db.execute("SELECT investigator,subject,country,territory,incident,sector FROM ja_context WHERE world=? AND id=?",(w,id)).fetchone()
    deny(row,'UNKNOWN_CASE')
    return row
def move(db,w,id,action):
    from transitions import Machine,MachineError
    state=db.execute("SELECT status FROM case_file WHERE world_id=? AND review_id=?",(w,id)).fetchone()[0]
    m=Machine(states=['INVESTIGATION','HEARD','DECIDED','APPEALED','FINAL','CLOSED'],initial=state,auto_transitions=False)
    for trigger,src,dst in [('hear','INVESTIGATION','HEARD'),('decide','HEARD','DECIDED'),('appeal','DECIDED','APPEALED'),('finalize','DECIDED','FINAL'),('resolve','APPEALED','FINAL'),('close','FINAL','CLOSED')]:
        m.add_transition(trigger,src,dst)
    try:m.trigger(action)
    except MachineError:raise Rejected('INVALID_PROCEDURE')
    db.execute("UPDATE case_file SET status=? WHERE world_id=? AND review_id=?",(m.state,w,id))
def open_case(db,a,w,id,q,subject,observations):
    now=tick(db,w);gate(db,a,w,q,'INVESTIGATE')
    deny(id and q.actor!=subject and len(observations)==2 and len(set(observations))==2,'INVALID_CASE')
    deny(not db.execute("SELECT 1 FROM case_file WHERE world_id=? AND review_id=?",(w,id)).fetchone(),'CASE_EXISTS')
    rows=[claim(db,w,q.actor,o,now) for o in observations]
    (c1,d1),(c2,d2)=rows
    deny(c1!=c2 and d1['author']!=d2['author'] and subject in (d1['author'],d2['author']) and q.actor not in (d1['author'],d2['author']) and (d1['incident'],d1['sector'])==(d2['incident'],d2['sector']),'NOT_INDEPENDENT_COMPARISON')
    deny(abs(d1['severity']-d2['severity'])>=20,'NO_MATERIAL_DISCREPANCY')
    db.execute("INSERT INTO case_file VALUES(?,?,'REPORT_REVIEW','INVESTIGATION',?)",(w,id,now))
    db.execute("INSERT INTO ja_context VALUES(?,?,?,?,?,?,?,?)",(w,id,q.actor,subject,q.country,q.territory,d1['incident'],d1['sector']))
    for oid,(cid,_) in zip(observations,rows):db.execute("INSERT INTO ja_evidence VALUES(?,?,?,?,?)",(w,id,cid,oid,q.actor))
    db.execute("INSERT INTO audit_finding VALUES(?,?,'DISCREPANCY_NOT_MISCONDUCT',?,?)",(w,'finding-'+id,now,id))
def verify_evidence(db,w,id,actor,observations,now):
    expected={x[0] for x in db.execute("SELECT claim FROM ja_evidence WHERE world=? AND id=?",(w,id))}
    deny(len(observations)==len(expected) and {claim(db,w,actor,o,now)[0] for o in observations}==expected,'INCOMPLETE_CASE_ACCESS')
def respond(db,w,id,actor,observations,statement):
    now=tick(db,w);_,subject,*_=context(db,w,id)
    deny(actor==subject and type(statement) is str and 0<len(statement)<=4000,'RIGHT_TO_BE_HEARD')
    verify_evidence(db,w,id,actor,observations,now)
    move(db,w,id,'hear')
    db.execute("INSERT INTO ja_response VALUES(?,?,?,?)",(w,id,actor,statement))
def outcomes(db,w,id):
    breach=db.execute('SELECT 1 FROM ja_breach WHERE world=? AND id=?',(w,id)).fetchone()
    return ('DISMISS','SUSPEND_MANDATE') if breach else ('DISMISS','REQUEST_CORRECTION')
def decide(db,a,w,id,q,observations,outcome):
    now=tick(db,w);investigator,subject,country,territory,*_=context(db,w,id)
    gate(db,a,w,q,'JUDGE',(country,territory))
    deny(q.actor not in (investigator,subject) and outcome in outcomes(db,w,id),'JUDICIAL_INDEPENDENCE')
    verify_evidence(db,w,id,q.actor,observations,now)
    deny(db.execute("SELECT 1 FROM ja_response WHERE world=? AND id=?",(w,id)).fetchone(),'NO_HEARING')
    move(db,w,id,'decide')
    db.execute("INSERT INTO judgment VALUES(?,?,'1',NULL,?,?)",(w,'judgment-'+id,outcome,id))
    # Existing fixture procedure keeps its original two-tick appeal window.
    # A new disciplinary case must use a qualified country norm.
    window=2
    if db.execute('SELECT 1 FROM ja_breach WHERE world=? AND id=?',(w,id)).fetchone():
        from legal_reference import resolve
        _,_,window=resolve(db,w,country,'disciplinary_appeal_window',now)
    db.execute("INSERT INTO ja_trial VALUES(?,?,?,?,?)",(w,id,q.actor,outcome,now+window))
def appeal(db,w,id,actor,statement):
    now=tick(db,w);_,subject,*_=context(db,w,id)
    row=db.execute("SELECT deadline FROM ja_trial WHERE world=? AND id=?",(w,id)).fetchone()
    deny(actor==subject and row and now<row[0] and type(statement) is str and 0<len(statement)<=4000,'APPEAL_UNAVAILABLE')
    move(db,w,id,'appeal')
    db.execute("INSERT INTO ja_appeal(world,id,statement) VALUES(?,?,?)",(w,id,statement))
def finalize(db,a,w,id,q,observations,outcome=None):
    now=tick(db,w);investigator,subject,country,territory,*_=context(db,w,id)
    gate(db,a,w,q,'FINALIZE',(country,territory))
    row=db.execute("SELECT judge,decision,deadline FROM ja_trial WHERE world=? AND id=?",(w,id)).fetchone()
    deny(row,'NO_JUDGMENT')
    judge,decision,deadline=row
    verify_evidence(db,w,id,q.actor,observations,now)
    appeal_row=db.execute("SELECT statement FROM ja_appeal WHERE world=? AND id=?",(w,id)).fetchone()
    deny(q.actor not in (investigator,subject),'JUDICIAL_INDEPENDENCE')
    if appeal_row:
        deny(q.actor!=judge and outcome in outcomes(db,w,id),'APPEAL_INDEPENDENCE')
        move(db,w,id,'resolve')
        db.execute("UPDATE ja_appeal SET judge=?,outcome=? WHERE world=? AND id=?",(q.actor,outcome,w,id))
        decision=outcome
    else:
        deny(now>=deadline and outcome is None,'APPEAL_WINDOW_OPEN')
        move(db,w,id,'finalize')
    db.execute("INSERT INTO judgment VALUES(?,?,'2',?,?,?)",(w,'judgment-'+id,now,decision,id))
def enforce(db,a,w,id,q):
    now=tick(db,w);investigator,subject,country,territory,*_=context(db,w,id)
    gate(db,a,w,q,'ENFORCE',(country,territory))
    deny(q.actor!=subject,'ENFORCEMENT_CONFLICT')
    row=db.execute("SELECT status,effective_at FROM judgment WHERE world_id=? AND judgment_id=? AND version='2'",(w,'judgment-'+id)).fetchone()
    deny(row and row[1]<=now,'NO_EFFECTIVE_JUDGMENT')
    deny(row[0]!='SUSPEND_MANDATE','CL_OWNER_REQUIRED')
    move(db,w,id,'close')
    if row[0]=='REQUEST_CORRECTION':
        db.execute("INSERT INTO ja_order VALUES(?,?,?,'CORRECTION_REQUEST',?)",(w,id,q.actor,now))
    return row[0]
def provenance(db,w,id,actor,observations):
    from prov.model import ProvDocument
    now=tick(db,w)
    verify_evidence(db,w,id,actor,observations,now)
    doc=ProvDocument();doc.add_namespace('sc','https://statecraft.invalid/justice/')
    review='sc:c'+fingerprint(id);doc.entity(review)
    for oid in observations:
        cid,_=claim(db,w,actor,oid,now);entity='sc:e'+fingerprint(cid)
        doc.entity(entity);doc.wasDerivedFrom(review,entity)
    return doc.serialize(format='json')

def acknowledge_order(db,w,id,actor):
    from legal_reference import resolve
    now=tick(db,w);_,subject,country,*_=context(db,w,id)
    deny(actor==subject and db.execute("SELECT 1 FROM ja_order WHERE world=? AND id=? AND kind='CORRECTION_REQUEST'",(w,id)).fetchone(),'NO_ORDER_NOTICE')
    old=db.execute('SELECT 1 FROM ja_compliance WHERE world=? AND id=?',(w,id)).fetchone()
    if old:return False
    rule,version,days=resolve(db,w,country,'correction_window',now)
    db.execute('INSERT INTO ja_compliance VALUES(?,?,?,?,?,?,NULL)',(w,id,now,now+days,rule,version))
    return True
def fulfill_order(db,w,id,actor,observation):
    now=tick(db,w);_,subject,_,_,incident,sector=context(db,w,id)
    deny(actor==subject,'WRONG_SUBJECT')
    row=db.execute('SELECT fulfilled FROM ja_compliance WHERE world=? AND id=?',(w,id)).fetchone()
    deny(row,'NO_ORDER_NOTICE')
    cid,d=claim(db,w,actor,observation,now)
    if row[0]:
        deny(row[0]==cid,'FULFILLMENT_CONFLICT');return False
    old=d.get('correction')
    evidence=db.execute('SELECT c.source_ref FROM ja_evidence e JOIN information_claim c ON c.world_id=e.world AND c.claim_id=e.claim WHERE e.world=? AND e.id=? AND e.claim=?',(w,id,old)).fetchone()
    deny(evidence and json.loads(evidence[0]).get('author')==subject and d['author']==subject and (d['incident'],d['sector'])==(incident,sector),'WRONG_CORRECTION')
    db.execute('UPDATE ja_compliance SET fulfilled=? WHERE world=? AND id=?',(cid,w,id))
    return True
def open_breach(db,a,w,id,q,original,mandate,observations):
    now=tick(db,w);investigator,subject,country,territory,incident,sector=context(db,w,original)
    gate(db,a,w,q,'INVESTIGATE',(country,territory))
    compliance=db.execute('SELECT deadline,fulfilled FROM ja_compliance WHERE world=? AND id=?',(w,original)).fetchone()
    deny(compliance and now>=compliance[0] and compliance[1] is None,'NO_ESTABLISHED_NONCOMPLIANCE')
    deny(q.actor!=subject,'INVESTIGATOR_CONFLICT')
    verify_evidence(db,w,original,q.actor,observations,now)
    target=db.execute("""SELECT m.character_038_character_id,j.world_country_036_country_instance_id,m.jurisdiction_040_jurisdiction_id FROM mandate m JOIN jurisdiction j ON j.world_id=m.world_id AND j.jurisdiction_id=m.jurisdiction_040_jurisdiction_id WHERE m.world_id=? AND m.mandate_id=? AND m.status='ACTIVE' AND m.valid_interval_from<=? AND (m.valid_interval_to IS NULL OR m.valid_interval_to>?)""",(w,mandate,now,now)).fetchone()
    deny(target==(subject,country,q.jurisdiction),'MANDATE_SCOPE')
    deny(not db.execute('SELECT 1 FROM ja_breach WHERE world=? AND original=?',(w,original)).fetchone(),'BREACH_ALREADY_FILED')
    db.execute("INSERT INTO case_file VALUES(?,?,'ORDER_NONCOMPLIANCE','INVESTIGATION',?)",(w,id,now))
    db.execute("INSERT INTO ja_context VALUES(?,?,?,?,?,?,?,?)",(w,id,q.actor,subject,country,territory,incident,sector))
    for oid in observations:
        cid,_=claim(db,w,q.actor,oid,now)
        db.execute('INSERT INTO ja_evidence VALUES(?,?,?,?,?)',(w,id,cid,oid,q.actor))
    db.execute('INSERT INTO ja_breach VALUES(?,?,?,?)',(w,id,original,mandate))
def suspend_mandate(db,a,w,id,q):
    # CL owner mutation in the same transaction, justified by a final JA decision.
    now=tick(db,w);investigator,subject,country,territory,*_=context(db,w,id)
    gate(db,a,w,q,'DISCIPLINE',(country,territory))
    deny(q.actor!=subject,'ENFORCEMENT_CONFLICT')
    previous=db.execute('SELECT mandate FROM ja_suspension WHERE world=? AND id=?',(w,id)).fetchone()
    if previous:return False
    row=db.execute("""SELECT b.mandate,c.fulfilled,j.status,j.effective_at FROM ja_breach b JOIN ja_compliance c ON c.world=b.world AND c.id=b.original JOIN judgment j ON j.world_id=b.world AND j.case_file_083_review_id=b.id AND j.version='2' WHERE b.world=? AND b.id=?""",(w,id)).fetchone()
    deny(row and row[1] is None and row[2]=='SUSPEND_MANDATE' and row[3]<=now,'NO_ENFORCEABLE_DISCIPLINE')
    mandate=row[0]
    target=db.execute("SELECT status,character_038_character_id,jurisdiction_040_jurisdiction_id FROM mandate WHERE world_id=? AND mandate_id=? AND valid_interval_from<=? AND (valid_interval_to IS NULL OR valid_interval_to>?)",(w,mandate,now,now)).fetchone()
    deny(target==('ACTIVE',subject,q.jurisdiction) and a.effective_status(db,w,mandate,now)=='ACTIVE','MANDATE_NOT_ACTIVE')
    from legal_reference import resolve
    rule,version,_=resolve(db,w,country,'disciplinary_suspension',now)
    deny(not db.execute("SELECT 1 FROM mandate_status_history WHERE world_id=? AND mandate_id=? AND effective_at=? AND recorded_at=?",(w,mandate,now,now)).fetchone(),'AMBIGUOUS_MANDATE_HISTORY')
    fact='ja-suspension-'+fingerprint([w,id])
    payload=canonical(dict(event='JA_MANDATE_SUSPENSION',case=id,mandate=mandate,status='SUSPENDED',effective=now,recorded=now))
    seq=db.execute('SELECT coalesce(max(commit_sequence),0)+1 FROM domain_fact WHERE world_id=?',(w,)).fetchone()[0]
    db.execute("INSERT INTO domain_fact VALUES(?,?,'CL',?,?,?,?,?,?)",(w,fact,payload,now,now,rule,version,seq))
    db.execute("INSERT INTO ja_suspension VALUES(?,?,?,?)",(w,id,mandate,fact))
    db.execute("INSERT INTO mandate_status_history VALUES(?,?,?,?,?,?,?)",(w,mandate,fact,now,now,'SUSPENDED',fact))
    db.execute("UPDATE mandate SET status='SUSPENDED' WHERE world_id=? AND mandate_id=?",(w,mandate))
    move(db,w,id,'close')
    return True
