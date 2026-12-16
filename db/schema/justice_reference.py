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
    CREATE TABLE IF NOT EXISTS ja_civil(world TEXT,id TEXT,beneficiary TEXT NOT NULL,loss INTEGER NOT NULL CHECK(loss>0),currency TEXT NOT NULL,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_context(world,id));
    CREATE TABLE IF NOT EXISTS ja_award(world TEXT,id TEXT,amount INTEGER NOT NULL CHECK(amount>0),rule TEXT NOT NULL,version TEXT NOT NULL,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_civil(world,id),FOREIGN KEY(world,rule,version) REFERENCES rule_version(world_id,rule_id,version));
    CREATE TABLE IF NOT EXISTS ja_debt(world TEXT,id TEXT,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_award(world,id));
    CREATE TABLE IF NOT EXISTS ja_payment(world TEXT,event TEXT,id TEXT NOT NULL,payer TEXT NOT NULL,payee TEXT NOT NULL,requested INTEGER NOT NULL,paid INTEGER NOT NULL CHECK(paid>0),entry TEXT NOT NULL,PRIMARY KEY(world,event),UNIQUE(world,entry),FOREIGN KEY(world,id) REFERENCES ja_debt(world,id),FOREIGN KEY(world,entry) REFERENCES journal_entry(world_id,journal_entry_id));
    CREATE TABLE IF NOT EXISTS ja_criminal(world TEXT,id TEXT,offense TEXT NOT NULL,occurred INTEGER NOT NULL,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_context(world,id));
    CREATE TABLE IF NOT EXISTS ja_sentence(world TEXT,id TEXT,duration INTEGER NOT NULL CHECK(duration>0),rule TEXT NOT NULL,version TEXT NOT NULL,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_criminal(world,id),FOREIGN KEY(world,rule,version) REFERENCES rule_version(world_id,rule_id,version));
    CREATE TABLE IF NOT EXISTS ja_disqualification(world TEXT,id TEXT,actor TEXT NOT NULL,country TEXT NOT NULL,start INTEGER NOT NULL,end INTEGER NOT NULL CHECK(end>start),PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_sentence(world,id),FOREIGN KEY(world,actor) REFERENCES character(world_id,character_id),FOREIGN KEY(world,country) REFERENCES world_country(world_id,country_instance_id));
    CREATE TABLE IF NOT EXISTS ja_rehabilitation(world TEXT,id TEXT,recorded INTEGER NOT NULL,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES ja_disqualification(world,id));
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
    if breach:return ('DISMISS','SUSPEND_MANDATE')
    if db.execute('SELECT 1 FROM ja_criminal WHERE world=? AND id=?',(w,id)).fetchone():return ('DISMISS','DISQUALIFY')
    if db.execute('SELECT 1 FROM ja_civil WHERE world=? AND id=?',(w,id)).fetchone():return ('DISMISS','RESTITUTION')
    return ('DISMISS','REQUEST_CORRECTION')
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
    if db.execute('SELECT 1 FROM ja_civil WHERE world=? AND id=?',(w,id)).fetchone():
        from legal_reference import resolve
        _,_,window=resolve(db,w,country,'civil_appeal_window',now)
        rule,version,cap=resolve(db,w,country,'civil_restitution_cap',now)
        loss=db.execute('SELECT loss FROM ja_civil WHERE world=? AND id=?',(w,id)).fetchone()[0]
        db.execute('INSERT INTO ja_award VALUES(?,?,?,?,?)',(w,id,min(cap,loss),rule,version))
    criminal=db.execute('SELECT occurred FROM ja_criminal WHERE world=? AND id=?',(w,id)).fetchone()
    if criminal:
        from legal_reference import resolve
        _,_,window=resolve(db,w,country,'criminal_appeal_window',now)
        # Pin sentence to the applicable norm as of the alleged conduct; require
        # a current rule as well and use the more lenient duration.
        old=resolve(db,w,country,'criminal_disqualification_duration',criminal[0])
        current=resolve(db,w,country,'criminal_disqualification_duration',now)
        rule,version,duration=min((old,current),key=lambda x:x[2])
        db.execute('INSERT INTO ja_sentence VALUES(?,?,?,?,?)',(w,id,duration,rule,version))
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
    deny(row[0] not in ('SUSPEND_MANDATE','RESTITUTION','DISQUALIFY'),'SPECIALIZED_OWNER_REQUIRED')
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

def open_civil(db,a,w,id,q,subject,beneficiary,observations):
    now=tick(db,w)
    deny(subject!=beneficiary and q.actor!=beneficiary,'CIVIL_CONFLICT')
    # A fictional independent damage assessment is a distinct, observed claim.
    rows=[claim(db,w,q.actor,o,now)[1] for o in observations]
    loss=[d['verified_loss'] for d in rows if d['author'] not in (subject,beneficiary,q.actor) and isinstance(d.get('verified_loss'),dict)]
    deny(len(loss)==1,'NO_INDEPENDENT_DAMAGE_ASSESSMENT')
    loss=loss[0]
    deny(set(loss)=={'subject','beneficiary','amount','currency'} and (loss['subject'],loss['beneficiary'],loss['currency'])==(subject,beneficiary,'TEST') and type(loss['amount']) is int and 0<loss['amount']<=10**12,'INVALID_DAMAGE_ASSESSMENT')
    deny(db.execute("SELECT 1 FROM character WHERE world_id=? AND character_id=? AND life_status='ALIVE'",(w,beneficiary)).fetchone(),'BENEFICIARY_UNAVAILABLE')
    open_case(db,a,w,id,q,subject,observations)
    db.execute("UPDATE case_file SET kind='CIVIL_RESTITUTION' WHERE world_id=? AND review_id=?",(w,id))
    db.execute('INSERT INTO ja_civil VALUES(?,?,?,?,?)',(w,id,beneficiary,loss['amount'],loss['currency']))
def register_debt(db,a,w,id,q):
    now=tick(db,w);investigator,subject,country,territory,*_=context(db,w,id)
    gate(db,a,w,q,'ENFORCE',(country,territory))
    beneficiary=db.execute('SELECT beneficiary FROM ja_civil WHERE world=? AND id=?',(w,id)).fetchone()
    deny(beneficiary and q.actor not in (subject,beneficiary[0]),'COLLECTION_CONFLICT')
    if db.execute('SELECT 1 FROM ja_debt WHERE world=? AND id=?',(w,id)).fetchone():return False
    row=db.execute("SELECT status,effective_at FROM judgment WHERE world_id=? AND judgment_id=? AND version='2'",(w,'judgment-'+id)).fetchone()
    deny(row and row[0]=='RESTITUTION' and row[1]<=now,'NO_ENFORCEABLE_AWARD')
    move(db,w,id,'close')
    db.execute('INSERT INTO ja_debt VALUES(?,?)',(w,id))
    return True
def outstanding(db,w,id):
    row=db.execute('SELECT a.amount FROM ja_debt d JOIN ja_award a ON a.world=d.world AND a.id=d.id WHERE d.world=? AND d.id=?',(w,id)).fetchone()
    deny(row,'NO_DEBT')
    paid=db.execute('SELECT COALESCE(SUM(paid),0) FROM ja_payment WHERE world=? AND id=?',(w,id)).fetchone()[0]
    deny(0<=paid<=row[0],'DEBT_RECONCILIATION')
    return row[0]-paid
def collect(db,a,w,id,event,q,payer,payee,requested,fault=False):
    from qualify_economic_reference import entry,balance
    now=tick(db,w);_,subject,country,territory,*_=context(db,w,id)
    gate(db,a,w,q,'COLLECT',(country,territory))
    row=db.execute('SELECT beneficiary,currency FROM ja_civil WHERE world=? AND id=?',(w,id)).fetchone()
    deny(row and q.actor not in (subject,row[0]) and type(requested) is int and requested>0 and q.amount==requested and q.currency==row[1] and event,'INVALID_COLLECTION')
    beneficiary,currency=row
    prior=db.execute('SELECT id,payer,payee,requested,paid FROM ja_payment WHERE world=? AND event=?',(w,event)).fetchone()
    if prior:
        deny(prior[:4]==(id,payer,payee,requested),'PAYMENT_CONFLICT');return prior[4]
    # Account selection is trusted PF cash-account configuration, not arbitrary
    # access to a debtor's accounts. Validate exact owner and open currency.
    for account,actor in [(payer,subject),(payee,beneficiary)]:
        owner=db.execute("""SELECT o.alt_character_character_id FROM account a JOIN account_owner o ON a.world_id=o.world_id AND a.account_owner_owner_id=o.owner_id WHERE a.world_id=? AND a.account_id=? AND a.currency=? AND a.status='OPEN' AND o.owner_kind='CHARACTER'""",(w,account,currency)).fetchone()
        deny(owner==(actor,),'ACCOUNT_SCOPE')
    before=balance(db,payer,world=w);other=balance(db,payee,world=w)
    deny(before>=0 and other>=0 and payer!=payee,'INVALID_CASH')
    paid=min(before,outstanding(db,w,id),requested)
    deny(paid>0,'NO_COLLECTIBLE_CASH')
    jid='ja-payment-'+fingerprint([w,event])
    entry(db,jid,[(payee,'DEBIT',paid),(payer,'CREDIT',paid)],now,world=w,currency=currency)
    if fault:raise RuntimeError('injected')
    db.execute('INSERT INTO ja_payment VALUES(?,?,?,?,?,?,?,?)',(w,event,id,payer,payee,requested,paid,jid))
    deny(balance(db,payer,world=w)==before-paid and balance(db,payee,world=w)==other+paid,'CASH_RECONCILIATION')
    return paid

def open_criminal(db,a,w,id,q,subject,observations):
    now=tick(db,w);gate(db,a,w,q,'INVESTIGATE')
    deny(id and subject!=q.actor and len(observations)==2 and len(set(observations))==2,'INVALID_CRIMINAL_CASE')
    deny(db.execute("SELECT 1 FROM character WHERE world_id=? AND character_id=? AND life_status='ALIVE'",(w,subject)).fetchone(),'SUBJECT_UNAVAILABLE')
    rows=[claim(db,w,q.actor,o,now) for o in observations]
    (c1,d1),(c2,d2)=rows
    deny(c1!=c2 and d1['author']!=d2['author'] and not {subject,q.actor}&{d1['author'],d2['author']} and (d1['incident'],d1['sector'])==(d2['incident'],d2['sector']),'INSUFFICIENT_INDEPENDENT_EVIDENCE')
    allegations=[d.get('allegation') for _,d in rows]
    deny(all(type(x) is dict and set(x)=={'subject','offense','occurred','piece'} and x['subject']==subject and x['offense']=='TEST_PUBLIC_OFFICE_ABUSE' and type(x['occurred']) is int and 0<=x['occurred']<=now and type(x['piece']) is str and x['piece'] for x in allegations),'NO_SPECIFIC_ALLEGATION')
    first,second=allegations
    deny(first['occurred']==second['occurred'] and first['piece']!=second['piece'],'DUPLICATE_OR_CONFLICTING_PIECE')
    from legal_reference import resolve
    resolve(db,w,q.country,'criminal_disqualification_duration',first['occurred'])
    deny(not db.execute("SELECT 1 FROM ja_criminal c JOIN ja_context x ON x.world=c.world AND x.id=c.id WHERE c.world=? AND x.subject=? AND x.country=? AND x.incident=? AND c.offense=?",(w,subject,q.country,d1['incident'],first['offense'])).fetchone(),'CRIMINAL_CASE_ALREADY_FILED')
    db.execute("INSERT INTO case_file VALUES(?,?,'CRIMINAL_REVIEW','INVESTIGATION',?)",(w,id,now))
    db.execute("INSERT INTO ja_context VALUES(?,?,?,?,?,?,?,?)",(w,id,q.actor,subject,q.country,q.territory,d1['incident'],d1['sector']))
    for oid,(cid,_) in zip(observations,rows):db.execute("INSERT INTO ja_evidence VALUES(?,?,?,?,?)",(w,id,cid,oid,q.actor))
    db.execute('INSERT INTO ja_criminal VALUES(?,?,?,?)',(w,id,first['offense'],first['occurred']))
def execute_sentence(db,a,w,id,q):
    now=tick(db,w);_,subject,country,territory,*_=context(db,w,id)
    gate(db,a,w,q,'ENFORCE',(country,territory))
    deny(q.actor!=subject,'ENFORCEMENT_CONFLICT')
    if db.execute('SELECT 1 FROM ja_disqualification WHERE world=? AND id=?',(w,id)).fetchone():return False
    row=db.execute("""SELECT j.status,j.effective_at,s.duration FROM judgment j JOIN ja_sentence s ON s.world=j.world_id AND s.id=j.case_file_083_review_id WHERE j.world_id=? AND s.id=? AND j.version='2'""",(w,id)).fetchone()
    deny(row and row[0]=='DISQUALIFY' and row[1]<=now,'NO_ENFORCEABLE_SENTENCE')
    move(db,w,id,'close')
    db.execute('INSERT INTO ja_disqualification VALUES(?,?,?,?,?,?)',(w,id,subject,country,now,now+row[2]))
    return True
def rehabilitate(db,a,w,id,q):
    now=tick(db,w);_,subject,country,territory,*_=context(db,w,id)
    gate(db,a,w,q,'REHABILITATE',(country,territory))
    deny(q.actor!=subject,'REHABILITATION_CONFLICT')
    row=db.execute('SELECT end FROM ja_disqualification WHERE world=? AND id=?',(w,id)).fetchone()
    deny(row and now>=row[0],'SENTENCE_NOT_SERVED')
    if db.execute('SELECT 1 FROM ja_rehabilitation WHERE world=? AND id=?',(w,id)).fetchone():return False
    db.execute('INSERT INTO ja_rehabilitation VALUES(?,?,?)',(w,id,now))
    return True
