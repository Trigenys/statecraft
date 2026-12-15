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
    """)
def propose(db,authority,world,id,q,sector,currency,amount):
    require(db.in_transaction,'owner transaction required')
    if not id or not sector or type(amount) is not int or not 0<amount<=2**63-1 or not currency or q.action!='PROPOSE':raise Rejected('INVALID_PROPOSAL')
    authority.check(db,world,q)
    payload=canonical(dict(request=asdict(q),sector=sector,currency=currency,amount=amount))
    old=db.execute('SELECT proposal FROM inst_decision WHERE world=? AND id=?',(world,id)).fetchone()
    if old:
        if old!=(payload,):raise Rejected('PROPOSAL_CONFLICT')
        return False
    db.execute("INSERT INTO inst_decision VALUES(?,?,?,?,?,?,?,?,?,'PROPOSED',NULL)",(world,id,payload,q.actor,q.country,q.territory,sector,currency,amount))
    return True
def approve(db,authority,world,id,q):
    require(db.in_transaction,'owner transaction required')
    authority.check(db,world,q)
    row=db.execute('SELECT actor,country,territory,sector,currency,amount,status,approval FROM inst_decision WHERE world=? AND id=?',(world,id)).fetchone()
    if not row:raise Rejected('UNKNOWN_PROPOSAL')
    actor,country,territory,sector,currency,amount,status,old=row
    if q.action!='APPROVE' or q.actor==actor or (q.country,q.territory,q.currency,q.amount)!=(country,territory,currency,amount):raise Rejected('APPROVAL_SCOPE')
    payload=canonical(asdict(q))
    if status=='APPROVED':
        if old!=payload:raise Rejected('APPROVAL_CONFLICT')
        return False
    changed=db.execute('UPDATE inst_budget SET reserved=reserved+? WHERE world=? AND country=? AND territory=? AND sector=? AND currency=? AND ceiling-reserved>=?',(amount,world,country,territory,sector,currency,amount)).rowcount
    if changed!=1:raise Rejected('APPROPRIATION_UNAVAILABLE')
    db.execute("UPDATE inst_decision SET status='APPROVED',approval=? WHERE world=? AND id=?",(payload,world,id))
    return True
