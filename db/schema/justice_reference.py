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
def decide(db,a,w,id,q,observations,outcome):
    now=tick(db,w);investigator,subject,country,territory,*_=context(db,w,id)
    gate(db,a,w,q,'JUDGE',(country,territory))
    deny(q.actor not in (investigator,subject) and outcome in ('DISMISS','REQUEST_CORRECTION'),'JUDICIAL_INDEPENDENCE')
    verify_evidence(db,w,id,q.actor,observations,now)
    deny(db.execute("SELECT 1 FROM ja_response WHERE world=? AND id=?",(w,id)).fetchone(),'NO_HEARING')
    move(db,w,id,'decide')
    db.execute("INSERT INTO judgment VALUES(?,?,'1',NULL,?,?)",(w,'judgment-'+id,outcome,id))
    db.execute("INSERT INTO ja_trial VALUES(?,?,?,?,?)",(w,id,q.actor,outcome,now+2))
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
        deny(q.actor!=judge and outcome in ('DISMISS','REQUEST_CORRECTION'),'APPEAL_INDEPENDENCE')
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
