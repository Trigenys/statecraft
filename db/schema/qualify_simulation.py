"""D05 second bounded batch, using the exact candidate schema.
Only explicitly selected blockers may be lifted inside disposable fixtures.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import sqlite3

from qualify import scripts
from qualify_roots import ROOT, Checks, require, tx, canonical, receipt, seed_rule, change_party, active_rule, fixture as root_fixture
from qualify_transactions import fixture, cents, post


def lift(db, *tables):
    for table in tables:
        for op in ('insert','update'):
            db.execute(f'DROP TRIGGER "unqualified_{table}_{op}"')


def pack(db):
    with tx(db):
        db.executemany("INSERT INTO country_pack_manifest VALUES(?,?,'2020-01-01','QUALIFIED','fixture')",[('p','1'),('p','2')])
        db.executemany("INSERT INTO world_country VALUES(?,?,'2020-01-01','ACTIVE','p','1')",[('w','c'),('other','c')])
        db.executemany("INSERT INTO territory VALUES(?,?,'t','Test','COUNTRY','2020-01-01',NULL,NULL)",[('p','1'),('p','2')])


def move_population(db, world, fid, kind, count, origin, destination, tick=20, fault=False):
    require(type(count) is int and count>0 and tick==20,'invalid flow count/time')
    require((kind in ('BIRTH','IMMIGRATION') and origin is None and destination is not None)
        or (kind in ('DEATH','EMIGRATION') and origin is not None and destination is None)
        or (kind=='INTERNAL_MOVE' and origin is not None and destination is not None and origin!=destination),'invalid flow endpoints')
    with tx(db):
        for cid, sign in ((origin,-1),(destination,1)):
            if cid is None: continue
            row=db.execute("""SELECT total, world_country_014_country_instance_id,territory_pack_id,territory_version
              FROM cohort WHERE world_id=? AND cohort_id=?""",(world,cid)).fetchone()
            require(row,'unknown cohort')
            pin=db.execute("""SELECT country_pack_manifest_002_pack_id,country_pack_manifest_002_version FROM world_country
              WHERE world_id=? AND country_instance_id=?""",(world,row[1])).fetchone()
            require(pin==row[2:],'cohort pack mismatch')
            named=db.execute("""SELECT count(DISTINCT character_id) FROM cohort_membership
              WHERE world_id=? AND cohort_018_cohort_id=? AND valid_interval_from<=?
              AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(world,cid,tick,tick)).fetchone()[0]
            require(row[0]+sign*count>=named,'anonymous residual underflow')
            db.execute('UPDATE cohort SET total=? WHERE world_id=? AND cohort_id=?',(row[0]+sign*count,world,cid))
            if fault and sign==-1: raise RuntimeError('injected')
        db.execute('INSERT INTO demographic_flow VALUES(?,?,?,?,?,?,?)',(world,fid,kind,count,tick,origin,destination))


def population():
    db=fixture(); c=Checks()
    try:
        pack(db)
        with tx(db):
            for w,id,total,ver in [('w','a',100,'1'),('w','b',40,'1'),('w','wrong',1,'2'),('other','z',30,'1')]:
                db.execute("INSERT INTO cohort VALUES(?,?,?,'RESIDENT_POPULATION','c','p',?,'t')",(w,id,total,ver))
            db.execute("INSERT INTO cohort_membership VALUES('w','a','m',0,NULL,'a')")
        def total(): return db.execute("SELECT sum(total) FROM cohort WHERE world_id='w' AND cohort_id IN ('a','b')").fetchone()[0]
        def flow(id,kind,n,a=None,b=None,**kw): return move_population(db,'w',id,kind,n,a,b,**kw)
        flow('move','INTERNAL_MOVE',20,'a','b')
        c.ok('internal conservation',total()==140)
        c.ok('cohort balances',db.execute("SELECT total FROM cohort WHERE world_id='w' AND cohort_id IN ('a','b') ORDER BY cohort_id").fetchall()==[(80,),(60,)])
        c.reject('self move',lambda:flow('bad','INTERNAL_MOVE',1,'a','a'))
        c.reject('zero population flow',lambda:flow('bad','BIRTH',0,b='a'))
        c.reject('bool is not count',lambda:flow('bad','BIRTH',True,b='a'))
        c.reject('invalid birth origin',lambda:flow('bad','BIRTH',1,'a','b'))
        c.reject('missing destination',lambda:flow('bad','INTERNAL_MOVE',1,'a'))
        c.reject('cross-world cohort',lambda:flow('bad','INTERNAL_MOVE',1,'a','z'))
        c.reject('wrong pack version',lambda:flow('bad','BIRTH',1,b='wrong'))
        c.reject('named residual protected',lambda:flow('bad','DEATH',80,'a'))
        c.reject('mid-move rollback',lambda:flow('fault','INTERNAL_MOVE',5,'a','b',fault=True),(RuntimeError,))
        c.ok('rollback conserved balances',total()==140)
        c.reject('duplicate flow identity',lambda:flow('move','INTERNAL_MOVE',1,'a','b'))
        c.ok('duplicate did not move again',db.execute("SELECT total FROM cohort WHERE world_id='w' AND cohort_id='a'").fetchone()==(80,))
        flow('birth','BIRTH',3,b='a'); flow('death','DEATH',2,'b')
        flow('imm','IMMIGRATION',7,b='b'); flow('em','EMIGRATION',4,'a')
        c.ok('external changes reconcile',total()==144)
        c.ok('other world unchanged',db.execute("SELECT total FROM cohort WHERE world_id='other'").fetchone()==(30,))
        c.ok('only successful flows persisted',db.execute('SELECT count(*) FROM demographic_flow').fetchone()==(5,))
        return c.items
    finally: db.close()


def political_fixture():
    db=root_fixture()
    seed_rule(db)
    with tx(db):
        db.executemany("INSERT INTO character VALUES(?,?,'CITIZEN','ALIVE')",[('w','a'),('w','b'),('other','a')])
        db.executemany("INSERT INTO office_definition VALUES('w',?,'1',?,0,NULL,'c',NULL,NULL)",[('o','LOCAL_COUNCILLOR'),('x','LOCAL_EXECUTIVE')])
        db.execute("INSERT INTO jurisdiction VALUES('w','j',0,NULL,'c')")
        db.execute("INSERT INTO jurisdiction VALUES('w','j2',0,NULL,'foreign')")
        db.executemany("INSERT INTO constituency VALUES(?,?,'seat','LOCAL_ELECTORAL','2020-01-01',NULL)",[('fiction','1'),('foreign','1')])
    return db


def open_election(db,eid,pack_id='fiction'):
    with tx(db):
        require(pack_id=='fiction','wrong office country pin')
        db.execute("INSERT INTO election VALUES('w',?,12,18,'OPEN','o','1',?,'1','seat','party-law','v2')",(eid,pack_id))
        db.execute("INSERT INTO electorate_snapshot VALUES('w',?,'s1',11,'FROZEN','party-law','v2')",(eid,))


def register_candidate(db,eid,cid,actor,route,nomination,registered_at=11):
    with tx(db):
        require(db.execute("SELECT 1 FROM election WHERE world_id='w' AND election_id=? AND status='OPEN'",(eid,)).fetchone(),'unsupported election')
        from legal_reference import eligible
        country,opens=db.execute("""SELECT o.world_country_035_country_instance_id,e.open_at FROM election e JOIN office_definition o ON o.world_id=e.world_id AND o.office_id=e.office_definition_053_office_id AND o.version=e.office_definition_053_version WHERE e.world_id='w' AND e.election_id=?""",(eid,)).fetchone()
        require(type(registered_at) is int and 0<=registered_at<=opens and registered_at<=db.execute("SELECT logical_time FROM world_session WHERE world_id='w'").fetchone()[0],'invalid registration time')
        require(eligible(db,'w',country,actor,registered_at),'candidate disqualified')
        if route=='PARTY_NOMINATION':
            require(nomination and db.execute("""SELECT 1 FROM nomination n JOIN party p ON p.world_id=n.world_id AND p.party_id=n.party_048_party_id
              WHERE n.world_id='w' AND n.nomination_id=? AND n.character_049_character_id=? AND n.status='ACCEPTED'
              AND n.decided_at IS NOT NULL AND n.decided_at<=? AND p.recognition_status='RECOGNIZED'""",(nomination,actor,registered_at)).fetchone(),'no accepted nomination')
        elif route=='INDEPENDENT':
            require(eid=='e' and nomination is None,'route not allowed by fixture')
        else: raise ValueError('unknown route')
        db.execute("INSERT INTO candidacy VALUES('w',?,?,'REGISTERED',?,?,?,?)",(cid,route,registered_at,actor,nomination,eid))
        db.execute("INSERT INTO election_option VALUES('w',?,?,'CANDIDATE','ADMISSIBLE')",(eid,cid))
        db.execute("INSERT INTO link_ma_163_candidacy_election_option VALUES('w',?,?,?)",(cid,eid,cid))


def cast_ballot(db,eid,bid,option,tick,valid=True):
    with tx(db):
        row=db.execute("SELECT open_at,close_at,status FROM election WHERE world_id='w' AND election_id=?",(eid,)).fetchone()
        require(row and row[2]=='OPEN' and row[0]<=tick<row[1],'poll closed')
        if valid:
            require(option and db.execute("SELECT 1 FROM election_option WHERE world_id='w' AND election_id=? AND option_id=? AND status='ADMISSIBLE'",(eid,option)).fetchone(),'invalid choice')
        else: require(option is None,'invalid ballot cannot count')
        db.execute("INSERT INTO ballot VALUES('w',?,'1',?,?,?)",(bid,canonical({'kind':'VALID'} if valid else {'kind':'INVALID','reason_code':'TEST_INVALID'}),eid,option))


def elections():
    db=political_fixture(); c=Checks()
    try:
        change_party(db,'w','c','p','reg','PENDING',10,register=True)
        change_party(db,'w','c','p','recognize','RECOGNIZED',10)
        with tx(db):
            db.execute("INSERT INTO nomination VALUES('w','n','ACCEPTED',10,'p','a')")
            db.execute("INSERT INTO nomination VALUES('w','bad','REFUSED',10,'p','b')")
        open_election(db,'e'); open_election(db,'e2')
        c.reject('wrong pack',lambda:open_election(db,'bad','foreign'))
        c.reject('refused nomination',lambda:register_candidate(db,'e','bad','b','PARTY_NOMINATION','bad'))
        c.reject('wrong nominee',lambda:register_candidate(db,'e','bad','b','PARTY_NOMINATION','n'))
        c.reject('unsupported independent route',lambda:register_candidate(db,'e2','bad','b','INDEPENDENT',None))
        register_candidate(db,'e','a','a','PARTY_NOMINATION','n')
        register_candidate(db,'e','b','b','INDEPENDENT',None)
        register_candidate(db,'e2','x','a','PARTY_NOMINATION','n')
        c.reject('before polling window',lambda:cast_ballot(db,'e','bad','a',11))
        c.reject('at closing boundary',lambda:cast_ballot(db,'e','bad','a',18))
        c.reject('cross-election option',lambda:cast_ballot(db,'e','bad','x',12))
        c.reject('valid ballot without option',lambda:cast_ballot(db,'e','bad',None,12))
        c.reject('invalid ballot with option',lambda:cast_ballot(db,'e','bad','a',12,False))
        cast_ballot(db,'e','1','a',12); cast_ballot(db,'e','2','a',13)
        cast_ballot(db,'e','3','b',17); cast_ballot(db,'e','4',None,17,False)
        c.reject('duplicate ballot',lambda:cast_ballot(db,'e','1','b',14))
        with tx(db):
            db.execute("UPDATE election SET status='CLOSED' WHERE world_id='w' AND election_id='e'")
        c.reject('closed election even within interval',lambda:cast_ballot(db,'e','bad','b',14))
        with tx(db):
            tally=dict(db.execute("""SELECT choice_option_option_id,count(*) FROM ballot
              WHERE world_id='w' AND election_055_election_id='e' AND json_extract(validity,'$.kind')='VALID'
              GROUP BY choice_option_option_id""").fetchall())
            require(tally=={'a':2,'b':1},'unexpected tally')
            db.execute("INSERT INTO certified_result VALUES('w','e','r1',19,'CERTIFIED','s1','party-law','v2')")
            for option,votes in tally.items():
                db.execute("INSERT INTO result_allocation VALUES('w','e','r1',?,?,?,?,NULL,NULL)",('alloc-'+option,str(votes),int(option=='a'),option))
            db.execute("UPDATE election SET status='CERTIFIED' WHERE world_id='w' AND election_id='e'")
        c.ok('valid count reconciles',tally=={'a':2,'b':1})
        c.ok('invalid ballot excluded',db.execute("SELECT count(*) FROM ballot WHERE election_055_election_id='e'").fetchone()==(4,))
        c.ok('one fictional seat reconciles',db.execute("SELECT sum(seats) FROM result_allocation").fetchone()==(1,))
        c.reject('duplicate option result',lambda:db.execute("INSERT INTO result_allocation VALUES('w','e','r1','duplicate','1',0,'a',NULL,NULL)"))
        c.ok('candidate distinct from mandate',db.execute('SELECT count(*) FROM mandate').fetchone()==(0,))
        return c.items
    finally: db.close()


def appoint(db,mid,actor,office,start,end):
    require(type(start) is int and type(end) is int and start<end,'bad interval')
    with tx(db):
        # Fictional incompatible pair o/x; both directions, only this jurisdiction.
        require(db.execute("SELECT 1 FROM office_definition WHERE world_id='w' AND office_id=? AND version='1' AND world_country_035_country_instance_id='c'",(office,)).fetchone(),'unknown office')
        from legal_reference import eligible
        require(eligible(db,'w','c',actor,start),'appointment disqualified')
        conflict=db.execute("""SELECT 1 FROM mandate WHERE world_id='w' AND character_038_character_id=? AND status='ACTIVE'
          AND office_definition_039_office_id IN ('o','x') AND valid_interval_from<?
          AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(actor,end,start)).fetchone()
        require(not conflict,'incompatible mandate overlap')
        db.execute("INSERT INTO mandate VALUES('w',?,?,?,'ACTIVE',?,?,'1','j',NULL,NULL)",(mid,start,end,actor,office))


def legislative_vote(db,vid,mid,actor,tick,round_id):
    with tx(db):
        require(db.execute("""SELECT 1 FROM mandate m JOIN session s ON s.world_id=m.world_id JOIN assembly a
          ON a.world_id=s.world_id AND a.assembly_id=s.assembly_065_assembly_id
          WHERE m.world_id='w' AND m.mandate_id=? AND m.character_038_character_id=? AND m.status='ACTIVE'
          AND m.valid_interval_from<=? AND (m.valid_interval_to IS NULL OR m.valid_interval_to>?)
          AND m.jurisdiction_040_jurisdiction_id=a.jurisdiction_064_jurisdiction_id
          AND s.session_id='s' AND s.status='OPEN' AND s.opens_at<=?""",(mid,actor,tick,tick,tick)).fetchone(),'no active voting authority')
        require(active_rule(db,'w','c','party-law','v2',tick),'rule inactive')
        require(db.execute("SELECT 1 FROM vote_subject WHERE world_id='w' AND subject_id='sub' AND version='1' AND status='OPEN' AND kind='BILL'").fetchone(),'subject closed')
        db.execute("INSERT INTO vote VALUES('w',?,'FOR',?,'s',?,'sub','1',?,?)",(vid,tick,mid,round_id,actor))


def institutions():
    db=political_fixture(); c=Checks()
    try:
        appoint(db,'m1','a','o',10,15)
        c.reject('incompatible overlap',lambda:appoint(db,'bad','a','x',14,17))
        appoint(db,'m2','a','x',15,20)
        appoint(db,'mb','b','o',10,20)
        c.ok('adjacency and separate actor',db.execute('SELECT count(*) FROM mandate').fetchone()==(3,))
        with tx(db):
            db.execute("INSERT INTO assembly VALUES('w','assembly','LOCAL_COUNCIL','j')")
            db.execute("INSERT INTO session VALUES('w','s',10,'OPEN','assembly','party-law','v2')")
            db.execute("INSERT INTO vote_subject VALUES('w','sub','1','BILL','OPEN','bill','1',NULL,NULL,NULL,'party-law','v2')")
        c.reject('before mandate',lambda:legislative_vote(db,'bad','m1','a',9,'1'))
        c.reject('wrong voter',lambda:legislative_vote(db,'bad','m1','b',11,'1'))
        c.reject('expired mandate',lambda:legislative_vote(db,'bad','m1','a',15,'1'))
        legislative_vote(db,'v1','m1','a',11,'1')
        c.reject('same actor via second mandate',lambda:legislative_vote(db,'bad','m2','a',16,'1'))
        legislative_vote(db,'v2','m2','a',16,'2')
        legislative_vote(db,'v3','mb','b',11,'1')
        with tx(db): db.execute("UPDATE vote_subject SET status='CLOSED' WHERE world_id='w' AND subject_id='sub'")
        c.reject('closed subject',lambda:legislative_vote(db,'bad','mb','b',12,'2'))
        c.ok('three valid votes',db.execute('SELECT count(*) FROM vote').fetchone()==(3,))
        c.ok('one vote per actor subject round',db.execute("SELECT count(*) FROM vote WHERE voter_character_id='a' AND round_id='1'").fetchone()==(1,))
        return c.items
    finally: db.close()


def allocate(db,aid,obligation,journal,amount,fault=False):
    value=cents(amount)
    with tx(db):
        due=db.execute("SELECT amount,currency,status FROM financial_obligation WHERE world_id='w' AND obligation_id=?",(obligation,)).fetchone()
        require(due and due[1]=='TEST' and due[2]=='OPEN','obligation not open')
        require(db.execute("SELECT count(*) FROM obligation_source WHERE world_id='w' AND obligation_id=? AND source_role='PRIMARY'",(obligation,)).fetchone()==(1,),'missing/duplicate primary source')
        require(db.execute("SELECT 1 FROM journal_entry WHERE world_id='w' AND journal_entry_id=? AND currency='TEST'",(journal,)).fetchone(),'journal/currency mismatch')
        lines=db.execute("SELECT side,amount FROM posting WHERE world_id='w' AND journal_entry_id=?",(journal,)).fetchall()
        deb=sum(cents(n) for s,n in lines if s=='DEBIT'); cre=sum(cents(n) for s,n in lines if s=='CREDIT')
        require(deb==cre and deb>0,'unbalanced journal')
        old=sum(cents(n) for n, in db.execute("SELECT amount FROM payment_allocation WHERE world_id='w' AND financial_obligation_091_obligation_id=?",(obligation,)))
        used=sum(cents(n) for n, in db.execute("SELECT amount FROM payment_allocation WHERE world_id='w' AND journal_entry_092_journal_entry_id=?",(journal,)))
        require(old+value<=cents(due[0]),'obligation overpayment')
        require(used+value<=deb,'journal overallocated')
        db.execute("INSERT INTO payment_allocation VALUES('w',?,?,'TEST',?,?)",(aid,amount,obligation,journal))
        if fault: raise RuntimeError('injected')
        if old+value==cents(due[0]): db.execute("UPDATE financial_obligation SET status='SETTLED' WHERE world_id='w' AND obligation_id=?",(obligation,))


def obligations():
    db=fixture(); c=Checks()
    try:
        lift(db,'tax_assessment')
        with tx(db):
            db.executemany("INSERT INTO account_owner VALUES('w',?,'CHARACTER',?,NULL,NULL,NULL,NULL,NULL)",[('oa','a'),('ob','b')])
            db.executemany("INSERT INTO account VALUES('w',?,'TEST','OPEN',?)",[('a','oa'),('b','ob')])
            for ob,amount in [('o','10.00'),('o2','9.00'),('missing','1.00')]:
                db.execute("INSERT INTO financial_obligation VALUES('w',?,?,'TEST',20,'OPEN',NULL)",(ob,amount))
                if ob!='missing':
                    db.execute("INSERT INTO tax_assessment VALUES('w',?,?,'TEST',20,'TEST_ISSUED')",(ob,amount))
                    db.execute("INSERT INTO obligation_source VALUES('w',?,'primary','TAX_ASSESSMENT','PRIMARY',?,NULL,NULL,NULL,NULL,NULL,NULL)",(ob,ob))
        for j,amount in [('j1','6.00'),('j2','4.00'),('j3','9.00')]:
            post(db,'w',j,'TEST',[('1','a','DEBIT',amount),('2','b','CREDIT',amount)])
        c.reject('missing primary source',lambda:allocate(db,'bad','missing','j1','1.00'))
        c.reject('journal overallocated',lambda:allocate(db,'bad','o','j1','7.00'))
        c.reject('overpayment',lambda:allocate(db,'bad','o','j3','11.00'))
        allocate(db,'a1','o','j1','6.00')
        c.ok('partial remains open',db.execute("SELECT status FROM financial_obligation WHERE obligation_id='o'").fetchone()==('OPEN',))
        c.reject('same journal reused beyond amount',lambda:allocate(db,'bad','o2','j1','1.00'))
        c.reject('injected rollback',lambda:allocate(db,'fault','o','j2','4.00',True),(RuntimeError,))
        c.ok('fault left no allocation',db.execute('SELECT count(*) FROM payment_allocation').fetchone()==(1,))
        c.reject('obligation remainder exceeded',lambda:allocate(db,'bad','o','j3','5.00'))
        allocate(db,'a2','o','j2','4.00')
        c.ok('exact settlement',db.execute("SELECT status FROM financial_obligation WHERE obligation_id='o'").fetchone()==('SETTLED',))
        c.reject('settled obligation refuses more',lambda:allocate(db,'bad','o','j3','1.00'))
        allocate(db,'a3','o2','j3','9.00')
        c.ok('second obligation settled',db.execute("SELECT status FROM financial_obligation WHERE obligation_id='o2'").fetchone()==('SETTLED',))
        c.ok('three allocations only',db.execute('SELECT count(*) FROM payment_allocation').fetchone()==(3,))
        return c.items
    finally: db.close()


def produce(db,batch,movements,fault=False):
    with tx(db):
        db.execute("INSERT INTO production_batch VALUES('w',?,'fixture','PLANNED','factory')",(batch,))
        for i,(mid,direction,item,count,unit,version) in enumerate(movements):
            require(type(count) is int and 0<count<=10**9,'invalid quantity')
            require(direction in ('INPUT_CONSUMED','OUTPUT_PRODUCED'),'unknown direction')
            row=db.execute("""SELECT i.quantity,i.unit,i.product_definition_176_pack_id,i.product_definition_176_version,i.product_definition_176_product_id,
              e.territory_pack_id,e.territory_version,p.unit FROM inventory i JOIN enterprise e
              ON e.world_id=i.world_id AND e.enterprise_id=i.enterprise_id JOIN product_definition p
              ON p.pack_id=i.product_definition_176_pack_id AND p.version=i.product_definition_176_version AND p.product_id=i.product_definition_176_product_id
              WHERE i.world_id='w' AND i.enterprise_id='factory' AND i.item_id=?""",(item,)).fetchone()
            require(row and row[1]==unit==row[7] and row[2:4]==row[5:7] and version==row[3],'unit or pack mismatch')
            next_qty=int(row[0])+(-count if direction=='INPUT_CONSUMED' else count)
            require(next_qty>=0,'insufficient stock')
            db.execute("UPDATE inventory SET quantity=? WHERE world_id='w' AND enterprise_id='factory' AND item_id=?",(str(next_qty),item))
            db.execute("INSERT INTO production_movement VALUES('w',?,?,?,?,?,?,?,?)",(mid,direction,str(count),unit,batch,row[2],row[3],row[4]))
            if fault and i==0: raise RuntimeError('injected')
        db.execute("UPDATE production_batch SET status='COMMITTED' WHERE world_id='w' AND batch_id=?",(batch,))


def stocks():
    db=fixture(); c=Checks()
    try:
        pack(db); lift(db,'enterprise','product_definition')
        with tx(db):
            db.execute("INSERT INTO enterprise VALUES('w','factory','TEST_FACTORY','TEST_ACTIVE','p','1','t','c')")
            db.executemany("INSERT INTO product_definition VALUES('p',?,?,?,'piece','TEST')",[('1','raw','Raw'),('1','finished','Finished'),('2','raw','Raw next')])
            db.executemany("INSERT INTO inventory VALUES('w','factory',?,?,'piece','p','1',?)",[('raw','10','raw'),('finished','0','finished')])
        good=[('m1','INPUT_CONSUMED','raw',3,'piece','1'),('m2','OUTPUT_PRODUCED','finished',2,'piece','1')]
        def balances(): return dict(db.execute('SELECT item_id,quantity FROM inventory'))
        c.reject('insufficient stock',lambda:produce(db,'bad',[('bad','INPUT_CONSUMED','raw',11,'piece','1')]))
        c.reject('wrong unit',lambda:produce(db,'bad',[('bad','INPUT_CONSUMED','raw',1,'kg','1')]))
        c.reject('wrong edition',lambda:produce(db,'bad',[('bad','INPUT_CONSUMED','raw',1,'piece','2')]))
        c.reject('noninteger quantity',lambda:produce(db,'bad',[('bad','INPUT_CONSUMED','raw',1.2,'piece','1')]))
        c.reject('mid-batch rollback',lambda:produce(db,'fault',good,True),(RuntimeError,))
        c.ok('rollback balances',balances()=={'raw':'10','finished':'0'})
        produce(db,'batch',good)
        c.ok('stock reconciled',balances()=={'raw':'7','finished':'2'})
        c.reject('duplicate batch',lambda:produce(db,'batch',good))
        c.reject('duplicate movement',lambda:produce(db,'new',good))
        c.reject('duplicate stock alias',lambda:db.execute("INSERT INTO inventory VALUES('w','factory','alias','0','piece','p','1','raw')"))
        c.ok('failed production did not mutate stock',balances()=={'raw':'7','finished':'2'})
        c.ok('single committed batch and two movements',db.execute('SELECT count(*) FROM production_batch').fetchone()==(1,) and db.execute('SELECT count(*) FROM production_movement').fetchone()==(2,))
        return c.items
    finally: db.close()


if __name__=='__main__':
    lanes={'population':population,'elections':elections,'institutions':institutions,'obligations':obligations,'stocks':stocks}
    p=argparse.ArgumentParser()
    p.add_argument('--lot',choices=(*lanes,'all'),default='all')
    arg=p.parse_args()
    selected=list(lanes) if arg.lot=='all' else [arg.lot]
    with ThreadPoolExecutor(max_workers=len(selected)) as pool:
        results=dict(zip(selected,pool.map(lambda name:lanes[name](),selected)))
    print(json.dumps({'sqlite':sqlite3.sqlite_version,'schema_sha256':[hashlib.sha256(s.encode()).hexdigest() for s in scripts(ROOT)],
      'lots':{k:{'checks':len(v),'results':v} for k,v in results.items()},'total':sum(map(len,results.values())),
      'status':'BOUNDED_FIXTURE_ONLY','limits':'Synthetic policy and data only. No country law, full authority, named demographic movement, secret ballot eligibility, settlement provenance, production recipe or deployment proof.'},indent=2))
