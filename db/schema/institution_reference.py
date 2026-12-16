"""Institutional reference: reuse D05 Authority inside owner transaction.
Fictional appropriation, reservations, distinct proposer/approver, no cash movement.
"""
from runtime_reference import require, Rejected, canonical
from dataclasses import asdict
def init(db):
    require(not db.in_transaction,'initialize before transaction')
    db.executescript("""
    CREATE TABLE IF NOT EXISTS inst_budget(world TEXT,country TEXT,territory TEXT,sector TEXT,currency TEXT,ceiling INTEGER NOT NULL CHECK(ceiling>=0),reserved INTEGER NOT NULL DEFAULT 0 CHECK(reserved>=0 AND reserved<=ceiling),PRIMARY KEY(world,country,territory,sector,currency));
    CREATE TABLE IF NOT EXISTS inst_decision(world TEXT,id TEXT,proposal TEXT NOT NULL,actor TEXT NOT NULL,country TEXT NOT NULL,territory TEXT NOT NULL,sector TEXT NOT NULL,currency TEXT NOT NULL,amount INTEGER NOT NULL CHECK(amount>0),status TEXT NOT NULL CHECK(status IN('PROPOSED','APPROVED')),approval TEXT,PRIMARY KEY(world,id));
    CREATE TABLE IF NOT EXISTS inst_scope(world TEXT,country TEXT,territory TEXT,sector TEXT,office TEXT,edition TEXT,action TEXT,PRIMARY KEY(world,country,territory,sector,office,edition,action));
    CREATE TABLE IF NOT EXISTS inst_report(world TEXT,id TEXT,sector TEXT,country TEXT,territory TEXT,payload TEXT NOT NULL,PRIMARY KEY(world,id));
    CREATE TABLE IF NOT EXISTS inst_execution(world TEXT,id TEXT,state TEXT NOT NULL CHECK(state IN('ASSIGNED','EXECUTING','COMPLETED','CANCELLED')),actor TEXT,mandate TEXT,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES inst_decision(world,id));
    CREATE TABLE IF NOT EXISTS inst_event(world TEXT,event TEXT,decision TEXT NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(world,event),FOREIGN KEY(world,decision) REFERENCES inst_decision(world,id));
    """)
def scoped(db,authority,world,q,sector):
    d=authority.check(db,world,q)
    if not db.execute("SELECT 1 FROM inst_scope WHERE world=? AND country=? AND territory=? AND sector=? AND office=? AND edition=? AND action=?",(world,q.country,q.territory,sector,d['office'],d['office_version'],q.action)).fetchone():
        raise Rejected('SECTOR_COMPETENCE')
    return d
def report(db,authority,world,id,q,sector,source,summary):
    require(db.in_transaction,'owner transaction required')
    if q.action!='REPORT' or not id or not source or not summary or len(summary)>4000:raise Rejected('INVALID_REPORT')
    scoped(db,authority,world,q,sector)
    payload=canonical(dict(request=asdict(q),source=source,summary=summary))
    old=db.execute('SELECT sector,country,territory,payload FROM inst_report WHERE world=? AND id=?',(world,id)).fetchone()
    if old:
        if old!=(sector,q.country,q.territory,payload):raise Rejected('REPORT_CONFLICT')
        return False
    db.execute('INSERT INTO inst_report VALUES(?,?,?,?,?,?)',(world,id,sector,q.country,q.territory,payload))
    return True
def propose(db,authority,world,id,q,sector,currency,amount,report_id=None):
    require(db.in_transaction,'owner transaction required')
    if not id or not sector or type(amount) is not int or not 0<amount<=2**63-1 or not currency or q.action!='PROPOSE':raise Rejected('INVALID_PROPOSAL')
    scoped(db,authority,world,q,sector)
    if report_id is not None and not db.execute('SELECT 1 FROM inst_report WHERE world=? AND id=? AND sector=? AND country=? AND territory=?',(world,report_id,sector,q.country,q.territory)).fetchone():raise Rejected('REPORT_SCOPE')
    data=dict(request=asdict(q),sector=sector,currency=currency,amount=amount)
    if report_id is not None:data['report_id']=report_id
    payload=canonical(data)
    old=db.execute('SELECT proposal FROM inst_decision WHERE world=? AND id=?',(world,id)).fetchone()
    if old:
        if old!=(payload,):raise Rejected('PROPOSAL_CONFLICT')
        return False
    db.execute("INSERT INTO inst_decision VALUES(?,?,?,?,?,?,?,?,?,'PROPOSED',NULL)",(world,id,payload,q.actor,q.country,q.territory,sector,currency,amount))
    return True
def approve(db,authority,world,id,q):
    require(db.in_transaction,'owner transaction required')
    row=db.execute('SELECT actor,country,territory,sector,currency,amount,status,approval FROM inst_decision WHERE world=? AND id=?',(world,id)).fetchone()
    if not row:raise Rejected('UNKNOWN_PROPOSAL')
    actor,country,territory,sector,currency,amount,status,old=row
    scoped(db,authority,world,q,sector)
    if q.action!='APPROVE' or q.actor==actor or (q.country,q.territory,q.currency,q.amount)!=(country,territory,currency,amount):raise Rejected('APPROVAL_SCOPE')
    payload=canonical(asdict(q))
    if status=='APPROVED':
        if old!=payload:raise Rejected('APPROVAL_CONFLICT')
        return False
    changed=db.execute('UPDATE inst_budget SET reserved=reserved+? WHERE world=? AND country=? AND territory=? AND sector=? AND currency=? AND ceiling-reserved>=?',(amount,world,country,territory,sector,currency,amount)).rowcount
    if changed!=1:raise Rejected('APPROPRIATION_UNAVAILABLE')
    db.execute("UPDATE inst_decision SET status='APPROVED',approval=? WHERE world=? AND id=?",(payload,world,id))
    return True

# transitions only computes a permitted next state; DB owns mutable state.
def next_state(state,action):
    from transitions import Machine, MachineError
    m=Machine(states=['APPROVED','ASSIGNED','EXECUTING','COMPLETED','CANCELLED'],initial=state,auto_transitions=False)
    m.add_transition('assign','APPROVED','ASSIGNED')
    m.add_transition('execute','ASSIGNED','EXECUTING')
    m.add_transition('close','EXECUTING','COMPLETED')
    m.add_transition('cancel',['APPROVED','ASSIGNED'],'CANCELLED')
    try:m.trigger(action.lower())
    except (MachineError,AttributeError):raise Rejected('INVALID_TRANSITION')
    return m.state
def advance(db,authority,world,event,id,q,assignee=None):
    require(db.in_transaction,'owner transaction required')
    if not event or q.action not in ('ASSIGN','EXECUTE','CLOSE','CANCEL'):raise Rejected('INVALID_EXECUTION')
    row=db.execute('SELECT country,territory,sector,currency,amount,status FROM inst_decision WHERE world=? AND id=?',(world,id)).fetchone()
    if not row:raise Rejected('UNKNOWN_PROPOSAL')
    country,territory,sector,currency,amount,status=row
    if status!='APPROVED' or (q.country,q.territory)!=(country,territory):raise Rejected('EXECUTION_SCOPE')
    scoped(db,authority,world,q,sector)
    payload=canonical(dict(request=asdict(q),assignee=None if assignee is None else asdict(assignee)))
    old=db.execute('SELECT decision,payload FROM inst_event WHERE world=? AND event=?',(world,event)).fetchone()
    if old:
        if old!=(id,payload):raise Rejected('EXECUTION_CONFLICT')
        return False
    current=db.execute('SELECT state,actor,mandate FROM inst_execution WHERE world=? AND id=?',(world,id)).fetchone()
    state,actor,mandate=current or ('APPROVED',None,None)
    target=next_state(state,q.action)
    if q.action=='ASSIGN':
        if assignee is None or assignee.action!='EXECUTE' or (assignee.country,assignee.territory)!=(country,territory):raise Rejected('INVALID_ASSIGNEE')
        scoped(db,authority,world,assignee,sector)
        actor,mandate=assignee.actor,assignee.mandate
    elif assignee is not None:raise Rejected('UNEXPECTED_ASSIGNEE')
    if q.action=='EXECUTE' and (q.actor,q.mandate)!=(actor,mandate):raise Rejected('WRONG_ASSIGNEE')
    if q.action=='CANCEL':
        changed=db.execute('UPDATE inst_budget SET reserved=reserved-? WHERE world=? AND country=? AND territory=? AND sector=? AND currency=? AND reserved>=?',(amount,world,country,territory,sector,currency,amount)).rowcount
        if changed!=1:raise Rejected('RESERVATION_MISMATCH')
    db.execute('INSERT INTO inst_execution VALUES(?,?,?,?,?) ON CONFLICT(world,id) DO UPDATE SET state=excluded.state,actor=excluded.actor,mandate=excluded.mandate',(world,id,target,actor,mandate))
    db.execute('INSERT INTO inst_event VALUES(?,?,?,?)',(world,event,id,payload))
    return True
