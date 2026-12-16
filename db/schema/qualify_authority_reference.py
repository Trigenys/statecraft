"""Executable authority checks, including revocation between scheduling and commit."""
from dataclasses import replace,asdict
import json
import sqlite3

from qualify_roots import Checks, canonical
from qualify_simulation import political_fixture,lift
from runtime_reference import Registry,Kernel,Envelope,Rejected,tx
from authority_reference import Authority,Competence,Request

RULE_SOURCE=canonical({'kind':'TEST_COMPETENCE','pack':'fiction','version':'1'})

def change(db,mid,change_id,status,effective,recorded):
    seq=db.execute("SELECT coalesce(max(commit_sequence),0)+1 FROM domain_fact WHERE world_id='w'").fetchone()[0]
    fid='status-'+change_id
    source=canonical(dict(event='TEST_MANDATE_STATUS',mandate=mid,status=status,effective=effective,recorded=recorded))
    db.execute("INSERT INTO domain_fact VALUES('w',?,'CL',?,?,?,'authority-law','1',?)",(fid,source,recorded,recorded,seq))
    db.execute("INSERT INTO mandate_status_history VALUES('w',?,?,?,?,?,?)",(mid,change_id,effective,recorded,status,fid))


def main():
    db=political_fixture(); c=Checks()
    try:
        lift(db,'scheduled_event')
        with tx(db):
            db.execute("UPDATE world_session SET phase='DUE_AUTHORITY' WHERE world_id='w'")
            db.execute("INSERT INTO rule_version VALUES('w','authority-law','1',0,30,0,?,'c')",(RULE_SOURCE,))
            db.executemany("INSERT INTO territory VALUES('fiction','1',?,?,'LOCAL_ADMINISTRATIVE','2020-01-01',NULL,NULL)",[('local','Local'),('elsewhere','Elsewhere')])
            db.execute("INSERT INTO link_ma_037_territory_jurisdiction VALUES('fiction','1','local','w','j')")
            db.executemany("INSERT INTO mandate VALUES('w',?,0,?,'ACTIVE',?,?,'1','j',NULL,NULL)",[('ma',25,'a','o'),('mb',40,'b','x')])
            change(db,'ma','a0','ACTIVE',0,0)
            change(db,'mb','b0','ACTIVE',0,0)
        manifest=db.execute("SELECT manifest_hash FROM country_pack_manifest WHERE pack_id='fiction' AND version='1'").fetchone()[0]
        a=Authority([Competence('fiction','1',manifest,'authority-law','1',RULE_SOURCE,office,'1',action,limit,currency)
                     for office,action,limit,currency in [('o','PROPOSE',None,None),('x','APPROVE',5000,'TEST')]])
        q=Request('a','ma','c','j','local','PROPOSE','authority-law','1')
        qb=Request('b','mb','c','j','local','APPROVE','authority-law','1',4000,'TEST')
        def check(q,world='w'):
            with tx(db): return a.check(db,world,q)
        def rejects(label,q,world='w'):
            c.reject(label,lambda:check(q,world),(Rejected,))
        c.ok('competent councillor proposes',check(q)['office']=='o')
        c.ok('executive has scoped approval',check(qb)['office']=='x')
        rejects('cannot use another mandate',replace(q,actor='b'))
        rejects('cannot approve without competence',replace(q,action='APPROVE',amount=1,currency='TEST'))
        rejects('cannot use foreign jurisdiction',replace(q,jurisdiction='j2',country='foreign'))
        rejects('cannot act outside linked territory',replace(q,territory='elsewhere'))
        rejects('cannot act in other world',q,'other')
        rejects('wrong legal edition',replace(q,version='2'))
        rejects('approval above competence ceiling',replace(qb,amount=5001))
        rejects('wrong currency',replace(qb,currency='OTHER'))
        rejects('boolean amount rejected',replace(qb,amount=True))
        rejects('nonfinancial proposal cannot spend',replace(q,amount=1,currency='TEST'))
        c.reject('must check inside transaction',lambda:a.check(db,'w',q))
        with tx(db):
            change(db,'mb','b1','SUSPENDED',21,20)
        c.ok('future suspension does not apply early',check(qb)['tick']==20)
        reg=Registry()
        def valid(p):
            return set(p)=={'request','id'} and type(p['request']) is dict and type(p['id']) is str and bool(p['id'])
        def handle(db,e,k):
            decision=a.check(db,e.world,Request(**e.payload['request']))
            db.execute("INSERT INTO publication VALUES(?,?,?,'RESTRICTED')",(e.world,e.payload['id'],decision['tick']))
        reg.register('PA','Decision','1',valid,handle)
        k=Kernel(reg)
        def enqueue(id,request,tick):
            with tx(db): k.enqueue(db,Envelope('w',id,'cmd-'+id,'PA','Decision','1',tick,'OWNER_EXECUTION',0,None,{'id':id,'request':asdict(request)}))
        enqueue('proposal',q,20)
        enqueue('approval',qb,21)
        k.advance(db,'w',20,'OWNER_EXECUTION')
        c.ok('proposal executes',k.dispatch(db,'w','proposal')=='APPLIED')
        c.ok('proposal does not create financial commitment',db.execute("SELECT count(*) FROM commitment").fetchone()==(0,))
        k.advance(db,'w',21,'OWNER_EXECUTION')
        rejects('stale status cache fails closed',qb)
        with tx(db): db.execute("UPDATE mandate SET status='SUSPENDED' WHERE world_id='w' AND mandate_id='mb'")
        c.ok('suspended after scheduling denied at commit',k.dispatch(db,'w','approval')=='REJECTED')
        c.ok('rejection reason recorded',db.execute("SELECT reason FROM command_receipt WHERE command_id='cmd-approval'").fetchone()==('MANDATE_NOT_ACTIVE',))
        c.ok('denied approval creates no publication',db.execute("SELECT count(*) FROM publication WHERE publication_id='approval'").fetchone()==(0,))
        c.ok('denied command idempotent',k.dispatch(db,'w','approval')=='REPLAY_REJECTED')
        with tx(db):
            change(db,'mb','b2','ACTIVE',22,21)
        k.advance(db,'w',22,'DUE_AUTHORITY')
        with tx(db): db.execute("UPDATE mandate SET status='ACTIVE' WHERE world_id='w' AND mandate_id='mb'")
        c.ok('restored mandate has authority for new command',check(qb)['tick']==22)
        enqueue('new-approval',qb,22)
        k.advance(db,'w',22,'OWNER_EXECUTION')
        c.ok('new decision allowed',k.dispatch(db,'w','new-approval')=='APPLIED')
        k.advance(db,'w',25,'DUE_AUTHORITY')
        rejects('mandate expiry exclusive',q)
        k.advance(db,'w',30,'DUE_AUTHORITY')
        rejects('rule expiry exclusive',qb)
        c.ok('exactly two authorized publications',db.execute("SELECT count(*) FROM publication").fetchone()==(2,))
        c.ok('no FK violations',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'sqlite':sqlite3.sqlite_version,'checks':len(c.items),'results':c.items,'status':'AUTHORITY_REFERENCE_ONLY'},indent=2))
    finally: db.close()

if __name__=='__main__': main()
