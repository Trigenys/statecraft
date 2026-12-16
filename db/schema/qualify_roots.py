"""D04 root qualification: bounded fictional owner adapters on exact candidate DDL.
Never use for a game save. Only three named blockers are lifted in disposable memory.
"""
import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
import sqlite3

from qualify import migrate, scripts

ROOT = Path(__file__).resolve().parent
ROOTS = ('rule_version', 'domain_fact', 'party')
STATUSES = {'PENDING', 'RECOGNIZED', 'REFUSED', 'SUSPENDED'}
TRANSITIONS = {('PENDING', 'RECOGNIZED'), ('PENDING', 'REFUSED'),
               ('RECOGNIZED', 'SUSPENDED'), ('SUSPENDED', 'RECOGNIZED')}
# This registry belongs exclusively to a fictional test pack, not a general law.
CLAUSES = {('fiction', '1', 'registration'): {'rule': 'party-law', 'authority': 'registrar'}}
AMENDMENTS = {('w', 'c', 'act', '1', 'amend-registration'): 'party-law'}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def digest(value):
    return hashlib.sha256(canonical(value).encode('ascii')).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


@contextmanager
def tx(db):
    db.execute('BEGIN IMMEDIATE')
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise


def fixture():
    db = sqlite3.connect(':memory:', isolation_level=None)
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA recursive_triggers=ON')
    migrate(db, scripts(ROOT))
    # Verify production guards exist before lifting only the three targeted guards.
    for table in ROOTS:
        for op in ('insert', 'update'):
            name = f'unqualified_{table}_{op}'
            require(db.execute("SELECT 1 FROM sqlite_schema WHERE type='trigger' AND name=?", (name,)).fetchone(), name)
            db.execute(f'DROP TRIGGER "{name}"')
    with tx(db):
        db.executemany("INSERT INTO world_session VALUES(?,20,'OWNER_EXECUTION','42','fixture-1')", [('w',), ('other',)])
        db.executemany("INSERT INTO country_pack_manifest VALUES(?,?,'2020-01-01',?,?)",
                       [('fiction','1','QUALIFIED',digest(CLAUSES[('fiction','1','registration')])),
                        ('fiction','2','DRAFT','draft'), ('foreign','1','QUALIFIED','foreign')])
        db.executemany("INSERT INTO world_country VALUES(?,?,'2020-01-01','ACTIVE',?,?)",
                       [('w','c','fiction','1'),('w','foreign','foreign','1'),
                        ('other','c','fiction','1'),('w','draft','fiction','2')])
        db.executemany("INSERT INTO bill VALUES(?,?,'1','ADOPTED',1)", [('w','bill'),('other','bill')])
        db.executemany("INSERT INTO enacted_act VALUES(?,?,'1',2,10,?,'bill','1')",
                       [('w','act','EFFECTIVE'),('other','act','EFFECTIVE'),('w','not-effective','ADOPTED')])
    return db


def country_pin(db, world, country):
    row = db.execute("""SELECT c.country_pack_manifest_002_pack_id,c.country_pack_manifest_002_version
        FROM world_country c JOIN country_pack_manifest p
        ON p.pack_id=c.country_pack_manifest_002_pack_id AND p.version=c.country_pack_manifest_002_version
        WHERE c.world_id=? AND c.country_instance_id=? AND c.status='ACTIVE' AND p.status='QUALIFIED'""",
        (world,country)).fetchone()
    require(row is not None, 'no qualified country pin')
    return row


def active_rule(db, world, country, rule, version, tick):
    return db.execute("""SELECT 1 FROM rule_version WHERE world_id=? AND rule_id=? AND version=?
        AND world_country_034_country_instance_id=? AND valid_interval_from<=?
        AND (valid_interval_to IS NULL OR valid_interval_to>?) AND recorded_at<=?""",
        (world,rule,version,country,tick,tick,tick)).fetchone() is not None


def add_rule(db, world, country, rule, version, start, end, recorded, source):
    require(db.in_transaction, 'owner transaction required')
    clock = db.execute('SELECT logical_time FROM world_session WHERE world_id=?',(world,)).fetchone()
    require(clock and type(start) is int and type(recorded) is int and 0<=start<=clock[0] and 0<=recorded<=clock[0]
            and (end is None or type(end) is int and end>start), 'invalid time')
    pin = country_pin(db, world, country)
    require(type(source) is dict, 'invalid source')
    if source.get('kind') == 'PACK_CLAUSE':
        require(set(source)=={'kind','pack','version','clause'}, 'invalid pack source')
        require((source['pack'],source['version'])==pin, 'wrong pack pin')
        require(CLAUSES.get((*pin,source['clause']),{}).get('rule')==rule, 'unknown clause/rule')
    elif source.get('kind') == 'ENACTED_ACT':
        require(set(source)=={'kind','act','version','clause'}, 'invalid act source')
        require(AMENDMENTS.get((world,country,source['act'],source['version'],source['clause']))==rule,
                'no scoped amendment authorization')
        act = db.execute("""SELECT status,effective_at FROM enacted_act
            WHERE world_id=? AND act_id=? AND version=?""",(world,source['act'],source['version'])).fetchone()
        require(act and act[0]=='EFFECTIVE' and act[1] is not None and act[1]<=start and act[1]<=recorded,
                'act not effective')
    else:
        raise ValueError('unknown source kind')
    overlap = db.execute("""SELECT 1 FROM rule_version WHERE world_id=? AND rule_id=?
        AND (valid_interval_to IS NULL OR valid_interval_to>?)
        AND (? IS NULL OR valid_interval_from<?)""",(world,rule,start,end,end)).fetchone()
    require(not overlap, 'overlapping rule version')
    db.execute('INSERT INTO rule_version VALUES(?,?,?,?,?,?,?,?)',
               (world,rule,version,start,end,recorded,canonical(source),country))


PACK_SOURCE = {'kind':'PACK_CLAUSE','pack':'fiction','version':'1','clause':'registration'}
ACT_SOURCE = {'kind':'ENACTED_ACT','act':'act','version':'1','clause':'amend-registration'}


def seed_rule(db):
    with tx(db):
        add_rule(db,'w','c','party-law','v1',0,10,0,PACK_SOURCE)
        add_rule(db,'w','c','party-law','v2',10,None,10,ACT_SOURCE)


def receipt(db, world, command, body, tick):
    require(db.in_transaction, 'owner transaction required')
    fp = digest(body)
    prior = db.execute('SELECT payload_fingerprint,status FROM command_receipt WHERE world_id=? AND command_id=?',
                       (world,command)).fetchone()
    if prior:
        require(prior==(fp,'APPLIED'), 'command identity conflict')
        return False
    db.execute('INSERT INTO command_receipt VALUES(?,?,?,?,?,?)',(world,command,fp,'APPLIED',None,tick))
    return True


def append_fact(db, world, fact, realm, event, source, tick):
    require(db.in_transaction, 'owner transaction required')
    require((realm,event) in {('CL','RuleImported'),('CL','RuleAmended'),('EP','PartyRegistered'),('EP','PartyRecognitionChanged')},
            'unknown event registry')
    require(type(source) is dict and set(source)=={'id','version','command','country','state'}, 'invalid fact source')
    clock = db.execute('SELECT logical_time FROM world_session WHERE world_id=?',(world,)).fetchone()
    require(clock and type(tick) is int and 0<=tick<=clock[0], 'invalid fact time')
    require(db.execute("SELECT 1 FROM command_receipt WHERE world_id=? AND command_id=? AND status='APPLIED' AND committed_at=?",
                       (world,source['command'],tick)).fetchone(), 'missing applied receipt')
    if realm=='CL':
        require(event=={'PACK_CLAUSE':'RuleImported','ENACTED_ACT':'RuleAmended'}.get(source['state']), 'event mismatch')
        row=db.execute('SELECT source_ref,world_country_034_country_instance_id FROM rule_version WHERE world_id=? AND rule_id=? AND version=?',
                       (world,source['id'],source['version'])).fetchone()
        require(row and row[1]==source['country'] and json.loads(row[0])['kind']==source['state'], 'source mismatch')
    else:
        row=db.execute('SELECT recognition_status,statute_version,world_country_045_country_instance_id FROM party WHERE world_id=? AND party_id=?',
                       (world,source['id'])).fetchone()
        require(row==(source['state'],source['version'],source['country']), 'source mismatch')
        require(event!='PartyRegistered' or source['state']=='PENDING', 'wrong initial status')
    # One fact per command in this deliberately bounded registry.
    prior=db.execute("SELECT 1 FROM domain_fact WHERE world_id=? AND json_extract(source_ref,'$.command')=?",
                     (world,source['command'])).fetchone()
    require(not prior,'duplicate command fact')
    seq=db.execute('SELECT coalesce(max(commit_sequence),0)+1 FROM domain_fact WHERE world_id=?',(world,)).fetchone()[0]
    db.execute('INSERT INTO domain_fact VALUES(?,?,?,?,?,?,?,?,?)',
               (world,fact,realm,canonical(dict(source,event=event,event_version='1')),tick,tick,None,None,seq))


def link(db, world, cause, effect, evidence=None):
    require(db.in_transaction,'owner transaction required')
    def sequence(fid):
        row=db.execute('SELECT commit_sequence FROM domain_fact WHERE world_id=? AND fact_id=?',(world,fid)).fetchone()
        require(row,'unknown fact')
        return row[0]
    require(sequence(cause)<sequence(effect),'causal order')
    require(evidence is None or sequence(evidence)<=sequence(effect),'future evidence')
    # The test proves order and identity only; it does not infer a causal relation.
    db.execute('INSERT INTO causal_link VALUES(?,?,?,?,?,?,?)',(world,cause,effect,'TEST_LINK',None,None,evidence))


def change_party(db, world, country, party, command, target, tick, *, register=False, fault=False):
    require(target in STATUSES,'unknown recognition code')
    body=dict(world=world,country=country,party=party,target=target,register=register,tick=tick)
    with tx(db):
        if not receipt(db,world,command,body,tick):
            return 'REPLAY'
        require(country_pin(db,world,country)==('fiction','1'),'unsupported recognition registry')
        rule_version='v1' if tick<10 else 'v2'
        require(active_rule(db,world,country,'party-law',rule_version,tick),'no applicable rule')
        if register:
            require(target=='PENDING','invalid initial recognition')
            db.execute('INSERT INTO party VALUES(?,?,?,?,?)',(world,party,target,'s1',country))
            db.execute('INSERT INTO party_statute_version VALUES(?,?,?,?,?,?,?)',
                       (world,party,'s1',tick,None,'party-law',rule_version))
        else:
            old=db.execute('SELECT recognition_status,statute_version,world_country_045_country_instance_id FROM party WHERE world_id=? AND party_id=?',(world,party)).fetchone()
            require(old and old[2]==country and (old[0],target) in TRANSITIONS,'invalid recognition transition')
            db.execute('UPDATE party SET recognition_status=? WHERE world_id=? AND party_id=?',(target,world,party))
        append_fact(db,world,'fact-'+command,'EP','PartyRegistered' if register else 'PartyRecognitionChanged',
                    dict(id=party,version='s1',country=country,command=command,state=target),tick)
        if fault:
            raise RuntimeError('injected')
    return 'APPLIED'


class Checks:
    def __init__(self):
        self.items=[]
    def ok(self,name,value):
        if not value:
            raise AssertionError(name)
        self.items.append(name)
    def reject(self,name,fn,errors=(ValueError,sqlite3.IntegrityError)):
        try:
            fn()
        except errors:
            self.items.append(name)
        else:
            raise AssertionError(name)


def legal():
    db=fixture(); c=Checks()
    try:
        seed_rule(db)
        c.ok('half-open boundary',active_rule(db,'w','c','party-law','v1',9) and not active_rule(db,'w','c','party-law','v1',10) and active_rule(db,'w','c','party-law','v2',10))
        c.ok('before record time rejected',not active_rule(db,'w','c','party-law','v2',9))
        c.ok('wrong jurisdiction rejected',not active_rule(db,'w','foreign','party-law','v2',10))
        def attempt(country, source, start=11, end=12, world='w', rule='party-law', recorded=11):
            with tx(db):
                add_rule(db,world,country,rule,'bad',start,end,recorded,source)
        c.reject('overlapping version',lambda:attempt('c',PACK_SOURCE))
        c.reject('wrong pack',lambda:attempt('foreign',PACK_SOURCE))
        c.reject('draft pack',lambda:attempt('draft',dict(PACK_SOURCE,version='2')))
        c.reject('unknown clause',lambda:attempt('c',dict(PACK_SOURCE,clause='missing')))
        c.reject('unknown rule',lambda:attempt('c',PACK_SOURCE,rule='other-rule'))
        c.reject('wrong source shape',lambda:attempt('c',dict(PACK_SOURCE,extra='x')))
        c.reject('foreign act scope',lambda:attempt('c',ACT_SOURCE,world='other'))
        c.reject('unapproved act',lambda:attempt('c',dict(ACT_SOURCE,act='not-effective')))
        c.reject('amendment not yet effective',lambda:attempt('c',ACT_SOURCE,start=9,end=10,recorded=9))
        c.reject('reversed interval',lambda:attempt('c',PACK_SOURCE,start=9,end=8))
        c.reject('future recording',lambda:attempt('c',PACK_SOURCE,recorded=21))
        c.reject('direct owner call outside transaction',lambda:add_rule(db,'w','c','party-law','bad',0,1,0,PACK_SOURCE))
        c.ok('no failed writes',db.execute('SELECT count(*) FROM rule_version').fetchone()==(2,))
        return c.items
    finally:
        db.close()


def causal():
    db=fixture(); c=Checks()
    try:
        seed_rule(db)
        def emit(fid,cid,version,kind,event,world='w',country='c',tick=10):
            with tx(db):
                receipt(db,world,cid,dict(id=fid,version=version,event=event),tick)
                append_fact(db,world,fid,'CL',event,dict(id='party-law',version=version,command=cid,country=country,state=kind),tick)
        emit('a','c1','v1','PACK_CLAUSE','RuleImported',tick=0)
        emit('b','c2','v2','ENACTED_ACT','RuleAmended')
        emit('c','c3','v2','ENACTED_ACT','RuleAmended')
        c.ok('monotonic sequence',db.execute('SELECT commit_sequence FROM domain_fact ORDER BY commit_sequence').fetchall()==[(1,),(2,),(3,)])
        c.reject('unknown event',lambda:emit('x','x','v2','ENACTED_ACT','Unknown'))
        c.reject('wrong owner event',lambda:emit('x','x','v2','ENACTED_ACT','RuleImported'))
        c.reject('missing source',lambda:emit('x','x','v9','ENACTED_ACT','RuleAmended'))
        c.reject('other world source',lambda:emit('x','x','v2','ENACTED_ACT','RuleAmended',world='other'))
        c.reject('wrong country',lambda:emit('x','x','v2','ENACTED_ACT','RuleAmended',country='foreign'))
        c.reject('duplicate command fact',lambda:emit('a','c1','v1','PACK_CLAUSE','RuleImported',tick=0))
        c.reject('command fingerprint conflict',lambda:emit('x','c1','v2','ENACTED_ACT','RuleAmended'))
        c.reject('future fact',lambda:emit('x','x','v2','ENACTED_ACT','RuleAmended',tick=21))
        c.ok('rollback of receipts',db.execute('SELECT count(*) FROM command_receipt').fetchone()==(3,))
        def connect(cause,effect,evidence=None):
            with tx(db):
                link(db,'w',cause,effect,evidence)
        connect('a','b','a')
        c.reject('reverse link',lambda:connect('b','a'))
        c.reject('self link',lambda:connect('a','a'))
        c.reject('future evidence',lambda:connect('a','b','c'))
        c.reject('missing cause',lambda:connect('missing','b'))
        c.reject('immutable fact update',lambda:db.execute("UPDATE domain_fact SET recorded_at=20"))
        c.reject('immutable fact delete',lambda:db.execute("DELETE FROM domain_fact"))
        for recursive in (0,1):
            db.execute(f'PRAGMA recursive_triggers={recursive}')
            c.reject(f'fact replacement by sequence {recursive}',lambda:db.execute("""INSERT OR REPLACE INTO domain_fact
                SELECT world_id,'replacement',source_realm,source_ref,occurred_at,recorded_at,rule_version_rule_id,rule_version_version,commit_sequence FROM domain_fact WHERE fact_id='a'"""))
            c.reject(f'fact replacement by identity {recursive}',lambda:db.execute("""INSERT OR REPLACE INTO domain_fact
                SELECT world_id,fact_id,source_realm,source_ref,occurred_at,recorded_at,rule_version_rule_id,rule_version_version,99 FROM domain_fact WHERE fact_id='a'"""))
        c.ok('fact count preserved',db.execute('SELECT count(*) FROM domain_fact').fetchone()==(3,))
        c.ok('link count preserved',db.execute('SELECT count(*) FROM causal_link').fetchone()==(1,))
        return c.items
    finally:
        db.close()


def political():
    db=fixture(); c=Checks()
    try:
        seed_rule(db)
        def change(cid,target,tick=11,**kw):
            return change_party(db,'w','c','p',cid,target,tick,**kw)
        c.ok('registration atomic',change('reg','PENDING',register=True)=='APPLIED')
        c.ok('same command replay',change('reg','PENDING',register=True)=='REPLAY')
        c.reject('unknown recognition',lambda:change('bad','BANANA'))
        c.reject('unauthorized transition',lambda:change('bad','SUSPENDED'))
        c.reject('different payload replay',lambda:change('reg','RECOGNIZED'))
        c.reject('invalid initial code',lambda:change_party(db,'w','c','q','bad','RECOGNIZED',11,register=True))
        c.reject('wrong country',lambda:change_party(db,'w','foreign','p','bad','RECOGNIZED',11))
        c.reject('other world without applicable rule',lambda:change_party(db,'other','c','p','bad','PENDING',11,register=True))
        c.reject('injected transaction rollback',lambda:change('fault','RECOGNIZED',fault=True),(RuntimeError,))
        c.ok('rollback state',db.execute("SELECT recognition_status FROM party").fetchone()==('PENDING',))
        c.ok('rollback receipt and fact',db.execute("SELECT count(*) FROM command_receipt").fetchone()==(1,) and db.execute("SELECT count(*) FROM domain_fact").fetchone()==(1,))
        c.ok('recognition',change('accept','RECOGNIZED')=='APPLIED')
        c.ok('suspension',change('suspend','SUSPENDED')=='APPLIED')
        c.ok('restoration',change('restore','RECOGNIZED')=='APPLIED')
        c.reject('invalid refusal after recognition',lambda:change('bad','REFUSED'))
        def partial():
            with tx(db):
                db.execute("INSERT INTO party VALUES('w','partial','PENDING','missing','c')")
        c.reject('deferred current statute FK rollback',partial)
        c.ok('no partial party',db.execute("SELECT count(*) FROM party").fetchone()==(1,))
        c.ok('same-party statute',db.execute('SELECT party_id,version FROM party_statute_version').fetchall()==[('p','s1')])
        c.ok('four facts and receipts',db.execute('SELECT count(*) FROM domain_fact').fetchone()==(4,) and db.execute('SELECT count(*) FROM command_receipt').fetchone()==(4,))
        c.ok('no FK violations',not db.execute('PRAGMA foreign_key_check').fetchall())
        return c.items
    finally:
        db.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--lot',choices=('legal','causal','political','all'),default='all')
    arg=parser.parse_args()
    lanes={'legal':legal,'causal':causal,'political':political}
    selected=list(lanes) if arg.lot=='all' else [arg.lot]
    with ThreadPoolExecutor(max_workers=len(selected)) as pool:
        results=dict(zip(selected,pool.map(lambda name:lanes[name](),selected)))
    print(json.dumps({'sqlite':sqlite3.sqlite_version,'schema_sha256':[hashlib.sha256(s.encode()).hexdigest() for s in scripts(ROOT)],
        'lots':{k:{'checks':len(v),'results':v} for k,v in results.items()},
        'total':sum(map(len,results.values())),
        'status':'BOUNDED_FIXTURE_ONLY','limits':'No real country law, complete fact registry, general authority engine, production activation or release. Three blockers lifted only in disposable memory.'},indent=2))
