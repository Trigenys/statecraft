"""D05 bounded owner-transaction qualification on the unmodified D04 schema.
Disposable fixtures; no write guard removed, no production adapter claim.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import hashlib
import json
import re
import sqlite3

from qualify import migrate, scripts
from qualify_roots import ROOT, Checks, require, tx, canonical, receipt

DIMENSIONS = {'openness','conscientiousness','extraversion','agreeableness','neuroticism'}


def fixture():
    db=sqlite3.connect(':memory:',isolation_level=None)
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA recursive_triggers=ON')
    migrate(db,scripts(ROOT))
    with tx(db):
        db.executemany("INSERT INTO world_session VALUES(?,20,'OWNER_EXECUTION','42','fixture-1')",[('w',),('other',)])
        db.executemany("INSERT INTO character VALUES(?,?,'CITIZEN','ALIVE')",[('w','a'),('w','b'),('other','a')])
    return db


def activate(db,world,actor,command,traits,fault=False):
    require(type(traits) is dict and set(traits)==DIMENSIONS,'exact OCEAN dimensions')
    require(all(type(v) is int and 5<=v<=95 for v in traits.values()),'invalid trait')
    with tx(db):
        if not receipt(db,world,command,dict(kind='activate',world=world,actor=actor,traits=traits),20):
            return 'REPLAY'
        require(db.execute("SELECT 1 FROM character WHERE world_id=? AND character_id=? AND life_status='ALIVE'",(world,actor)).fetchone(),'actor unavailable')
        db.execute('INSERT INTO character_psychology VALUES('+','.join('?'*21)+')',
                   (world,actor,'OCEAN-v4','INTJ',50,50,50,50,50,50,50,50,70,70,0,20,None,0,0,0,0))
        for i,(dimension,value) in enumerate(sorted(traits.items())):
            db.execute('INSERT INTO character_trait_state VALUES(?,?,?,?,0,0)',(world,actor,dimension,value))
            if fault and i==1:
                raise RuntimeError('injected')
        require(db.execute('SELECT count(*) FROM character_trait_state WHERE world_id=? AND character_id=?',(world,actor)).fetchone()==(5,), 'incomplete profile')
    return 'APPLIED'


def psychology():
    db=fixture(); c=Checks()
    try:
        values={k:50 for k in DIMENSIONS}
        c.ok('inactive character has no profile',db.execute('SELECT count(*) FROM character_psychology').fetchone()==(0,))
        c.reject('missing trait',lambda:activate(db,'w','a','bad',{k:v for k,v in values.items() if k!='openness'}))
        c.reject('extra trait',lambda:activate(db,'w','a','bad',dict(values,luck=50)))
        c.reject('bool is not a trait',lambda:activate(db,'w','a','bad',dict(values,openness=True)))
        c.reject('out-of-range trait',lambda:activate(db,'w','a','bad',dict(values,openness=96)))
        c.reject('mid-activation failure',lambda:activate(db,'w','a','fault',values,True),(RuntimeError,))
        c.ok('profile traits and receipt all rolled back',all(db.execute('SELECT count(*) FROM '+t).fetchone()==(0,) for t in ('character_psychology','character_trait_state','command_receipt')))
        c.ok('atomic activation',activate(db,'w','a','act',values)=='APPLIED')
        c.ok('five dimensions exact',dict(db.execute('SELECT dimension,value FROM character_trait_state WHERE world_id=? AND character_id=?',('w','a')).fetchall())==values)
        c.ok('same replay',activate(db,'w','a','act',values)=='REPLAY')
        c.reject('changed payload replay',lambda:activate(db,'w','a','act',dict(values,openness=70)))
        c.reject('second profile',lambda:activate(db,'w','a','other-command',values))
        c.reject('unknown actor',lambda:activate(db,'w','missing','bad',values))
        c.ok('cross-world same identity isolated',activate(db,'other','a','act',dict(values,openness=65))=='APPLIED')
        c.ok('no duplicate or partial activation',db.execute('SELECT count(*) FROM character_trait_state').fetchone()==(10,) and db.execute('SELECT count(*) FROM command_receipt').fetchone()==(2,))
        return c.items
    finally:
        db.close()


def access(db,world,actor,claim,tick):
    # This fixture supports public publications and named-character CLAIM_READ grants only.
    row=db.execute("""SELECT p.visibility,p.published_at FROM information_claim c JOIN publication p
      ON p.world_id=c.world_id AND p.publication_id=c.publication_123_publication_id
      WHERE c.world_id=? AND c.claim_id=?""",(world,claim)).fetchone()
    if not row or row[1]>tick:
        return None
    if row[0]=='PUBLIC':
        return 'PUBLIC'
    grant=db.execute("""SELECT 1 FROM access_grant g JOIN information_recipient r
      ON r.world_id=g.world_id AND r.recipient_id=g.information_recipient_181_recipient_id
      WHERE g.world_id=? AND g.information_claim_124_claim_id=? AND r.kind='CHARACTER'
      AND r.alt_character_character_id=? AND g.valid_interval_from<=?
      AND (g.valid_interval_to IS NULL OR g.valid_interval_to>?)
      AND g.scope=?""",(world,claim,actor,tick,tick,canonical({'kind':'CLAIM_READ'}))).fetchone()
    return 'RESTRICTED' if grant else None


def observe(db,world,actor,claim,tick,oid):
    with tx(db):
        clock=db.execute('SELECT logical_time FROM world_session WHERE world_id=?',(world,)).fetchone()
        require(clock and type(tick) is int and 0<=tick<=clock[0],'invalid exposure time')
        visibility=access(db,world,actor,claim,tick)
        require(visibility,'not authorized')
        db.execute('INSERT INTO actor_observation VALUES(?,?,?,?,?,?,NULL)',(world,oid,tick,visibility,actor,claim))
        db.execute('INSERT INTO memory VALUES(?,?,?,?,?,?)',(world,'m-'+oid,tick,50,actor,oid))


def knowledge(db,world,actor,tick):
    # No canonical fact identifiers or other actors' observations in the projection.
    return db.execute("""SELECT o.claim_claim_id FROM actor_observation o
      WHERE o.world_id=? AND o.character_030_character_id=? AND o.observed_at<=?
      ORDER BY o.observed_at,o.observation_id""",(world,actor,tick)).fetchall()


def information():
    db=fixture(); c=Checks()
    try:
        with tx(db):
            for pid,at,vis in [('pub',2,'PUBLIC'),('secret',3,'RESTRICTED'),('future',18,'PUBLIC')]:
                db.execute('INSERT INTO publication VALUES(?,?,?,?)',('w',pid,at,vis))
                db.execute('INSERT INTO information_claim VALUES(?,?,?,?,?,?,NULL)',('w',pid,'ASSERTION',None,canonical({'kind':'UNKNOWN'}),pid))
            db.execute("INSERT INTO information_recipient VALUES('w','ra','CHARACTER','a',NULL,NULL,NULL,NULL)")
            db.execute("INSERT INTO access_grant VALUES('w','g',5,10,?,'secret','ra')",(canonical({'kind':'CLAIM_READ'}),))
        c.reject('unpublished public claim',lambda:observe(db,'w','a','pub',1,'early'))
        c.reject('restricted before grant',lambda:observe(db,'w','a','secret',4,'early'))
        c.reject('wrong beneficiary',lambda:observe(db,'w','b','secret',5,'bad'))
        c.reject('other world',lambda:observe(db,'other','a','secret',5,'bad'))
        c.reject('expired grant boundary',lambda:observe(db,'w','a','secret',10,'expired'))
        c.reject('future claim',lambda:observe(db,'w','a','future',17,'future'))
        c.reject('future logical exposure',lambda:observe(db,'w','a','pub',21,'future'))
        observe(db,'w','a','pub',2,'o1'); observe(db,'w','a','secret',5,'o2')
        observe(db,'w','b','pub',6,'o3')
        c.ok('as-of excludes future observation',knowledge(db,'w','a',4)==[('pub',)])
        c.ok('authorized past knowledge retained in fixture',knowledge(db,'w','a',10)==[('pub',),('secret',)])
        c.ok('other actor cannot see secret',knowledge(db,'w','b',20)==[('pub',)])
        c.ok('other world no knowledge',knowledge(db,'other','a',20)==[])
        c.reject('memory cannot change observer',lambda:db.execute("INSERT INTO memory VALUES('w','bad',5,50,'b','o2')"))
        c.ok('memory dates equal exposure',db.execute("""SELECT count(*) FROM memory m JOIN actor_observation o
          ON m.world_id=o.world_id AND m.actor_observation_029_observation_id=o.observation_id
          WHERE m.observed_at=o.observed_at""").fetchone()==(3,))
        c.ok('no rejected observation persisted',db.execute('SELECT count(*) FROM actor_observation').fetchone()==(3,))
        return c.items
    finally:
        db.close()


# Fixed two-decimal fictional currency, exact integer cents; no floating-point sums.
def cents(amount):
    require(type(amount) is str and re.fullmatch(r'(0|[1-9][0-9]{0,11})\.[0-9]{2}',amount),'noncanonical amount')
    value=int(Decimal(amount)*100)
    require(value>0,'nonpositive amount')
    return value


def post(db,world,entry,currency,lines,fault=False):
    require(currency=='TEST','unsupported currency')
    require(len(lines)>=2 and len({l[0] for l in lines})==len(lines),'invalid lines')
    sums={'DEBIT':0,'CREDIT':0}
    with tx(db):
        for lid,account,side,amount in lines:
            require(side in sums,'invalid side')
            require(db.execute("SELECT 1 FROM account WHERE world_id=? AND account_id=? AND currency=? AND status='OPEN'",(world,account,currency)).fetchone(),'account/currency mismatch')
            sums[side]+=cents(amount)
        require(sums['DEBIT']==sums['CREDIT'],'unbalanced entry')
        db.execute('INSERT INTO journal_entry VALUES(?,?,?,20)',(world,entry,currency))
        for i,(lid,account,side,amount) in enumerate(lines):
            db.execute('INSERT INTO posting VALUES(?,?,?,?,?,?)',(world,entry,lid,side,amount,account))
            if fault and i==0:
                raise RuntimeError('injected')
    return sums['DEBIT']


def finance():
    db=fixture(); c=Checks()
    try:
        with tx(db):
            db.execute("INSERT INTO account_owner VALUES('w','oa','CHARACTER','a',NULL,NULL,NULL,NULL,NULL)")
            db.execute("INSERT INTO account_owner VALUES('w','ob','CHARACTER','b',NULL,NULL,NULL,NULL,NULL)")
            db.executemany("INSERT INTO account VALUES('w',?,?,?,?)",[('a','TEST','OPEN','oa'),('b','TEST','OPEN','ob'),('closed','TEST','CLOSED','ob'),('fx','OTHER','OPEN','ob')])
        lines=[('1','a','DEBIT','0.10'),('2','a','DEBIT','0.20'),('3','b','CREDIT','0.30')]
        c.reject('unbalanced',lambda:post(db,'w','bad','TEST',lines[:-1]))
        c.reject('wrong currency account',lambda:post(db,'w','bad','TEST',[lines[0],('2','fx','CREDIT','0.10')]))
        c.reject('closed account',lambda:post(db,'w','bad','TEST',[lines[0],('2','closed','CREDIT','0.10')]))
        c.reject('other world account',lambda:post(db,'other','bad','TEST',lines))
        c.reject('float input rejected',lambda:cents(0.1))
        c.reject('extra precision',lambda:cents('0.001'))
        c.reject('exponent',lambda:cents('1e2'))
        c.reject('negative',lambda:cents('-1.00'))
        c.reject('zero',lambda:cents('0.00'))
        c.reject('leading zero',lambda:cents('01.00'))
        c.reject('duplicate line identity',lambda:post(db,'w','bad','TEST',[lines[0],('1','b','CREDIT','0.10')]))
        c.reject('interrupted posting',lambda:post(db,'w','fault','TEST',lines,True),(RuntimeError,))
        c.ok('journal rollback',db.execute('SELECT count(*) FROM journal_entry').fetchone()==(0,) and db.execute('SELECT count(*) FROM posting').fetchone()==(0,))
        c.ok('exact 0.10 + 0.20 = 0.30',post(db,'w','j','TEST',lines)==30)
        c.reject('duplicate journal identity',lambda:post(db,'w','j','TEST',lines))
        c.ok('three committed postings',db.execute('SELECT count(*) FROM posting').fetchone()==(3,))
        return c.items
    finally:
        db.close()


def reserve(db,world,agenda,rid,start,end):
    require(type(start) is int and type(end) is int and 0<=start<end,'invalid finite interval')
    with tx(db):
        row=db.execute('SELECT character_073_character_id,window_from,window_to FROM agenda WHERE world_id=? AND agenda_id=?',(world,agenda)).fetchone()
        require(row and start>=row[1] and (row[2] is None or end<=row[2]),'outside agenda window')
        clash=db.execute("""SELECT 1 FROM agenda_reservation r JOIN agenda a
          ON a.world_id=r.world_id AND a.agenda_id=r.agenda_074_agenda_id
          WHERE r.world_id=? AND a.character_073_character_id=? AND r.status='RESERVED'
          AND r.interval_from<? AND (r.interval_to IS NULL OR r.interval_to>?)""",
          (world,row[0],end,start)).fetchone()
        require(not clash,'overlapping actor reservation')
        db.execute("INSERT INTO agenda_reservation VALUES(?,?,?,?,'RESERVED',?,NULL,NULL)",(world,rid,start,end,agenda))


def agenda():
    db=fixture(); c=Checks()
    try:
        with tx(db):
            db.executemany('INSERT INTO agenda VALUES(?,?,0,40,?,?)',[('w','a1','40','a'),('w','a2','40','a'),('w','b1','40','b'),('other','a1','40','a')])
        reserve(db,'w','a1','r1',5,10)
        c.reject('overlap same agenda',lambda:reserve(db,'w','a1','bad',9,11))
        c.reject('overlap different agenda same actor',lambda:reserve(db,'w','a2','bad',6,8))
        c.reject('interval containment',lambda:reserve(db,'w','a2','bad',0,20))
        c.reject('open end forbidden',lambda:reserve(db,'w','a2','bad',12,None))
        c.reject('zero duration',lambda:reserve(db,'w','a2','bad',12,12))
        c.reject('outside window',lambda:reserve(db,'w','a2','bad',39,41))
        reserve(db,'w','a2','r2',10,12)
        reserve(db,'w','b1','r3',5,10)
        reserve(db,'other','a1','r1',5,10)
        c.ok('adjacency, distinct actor and distinct world allowed',db.execute('SELECT count(*) FROM agenda_reservation').fetchone()==(4,))
        with tx(db):
            db.execute("UPDATE agenda_reservation SET status='RELEASED' WHERE world_id='w' AND reservation_id='r1'")
        reserve(db,'w','a2','r4',5,10)
        c.ok('released slot reusable',db.execute("SELECT count(*) FROM agenda_reservation WHERE world_id='w' AND status='RESERVED'").fetchone()==(3,))
        c.ok('history retained',db.execute("SELECT status FROM agenda_reservation WHERE world_id='w' AND reservation_id='r1'").fetchone()==('RELEASED',))
        c.ok('no FK violations',not db.execute('PRAGMA foreign_key_check').fetchall())
        return c.items
    finally:
        db.close()


if __name__=='__main__':
    lanes={'psychology':psychology,'information':information,'finance':finance,'agenda':agenda}
    p=argparse.ArgumentParser()
    p.add_argument('--lot',choices=(*lanes,'all'),default='all')
    arg=p.parse_args()
    selected=list(lanes) if arg.lot=='all' else [arg.lot]
    with ThreadPoolExecutor(max_workers=len(selected)) as pool:
        results=dict(zip(selected,pool.map(lambda name:lanes[name](),selected)))
    print(json.dumps({'sqlite':sqlite3.sqlite_version,'schema_sha256':[hashlib.sha256(s.encode()).hexdigest() for s in scripts(ROOT)],
      'lots':{k:{'checks':len(v),'results':v} for k,v in results.items()},'total':sum(map(len,results.values())),
      'status':'BOUNDED_FIXTURE_ONLY','limits':'No production activation. No complete permission engine, OCEAN evolution, payment allocation, journal immutability, concurrency/load or full task assignment proof.'},indent=2))
