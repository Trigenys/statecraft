"""Native SQLite research fixture. Not a complete D04 schema or real country law."""
import hashlib
import json
import sqlite3
import tempfile
from pathlib import Path

REGISTRY = {
    ('PA', 'ExpireTask', '1'): ('task', 'task_id', ('OPEN', 'OFFERED'), 'EXPIRED', 'TaskExpired'),
    ('CN', 'ExpireScene', '1'): ('scene_instance', 'scene_id', ('CANDIDATE', 'PRESENTED', 'CHOICE_PENDING'), 'EXPIRED', 'SceneExpired'),
    ('EP', 'CloseElection', '1'): ('election', 'election_id', ('OPEN',), 'CLOSED', 'ElectionClosed'),
}
PHASES = ('DUE_AUTHORITY', 'AUTONOMOUS_INTENT', 'OWNER_EXECUTION', 'PUBLICATION_OBSERVATION', 'NARRATIVE_SELECTION')
SCHEMA = """
CREATE TABLE world_session(world_id TEXT PRIMARY KEY, tick INTEGER NOT NULL CHECK(tick>=0), phase INTEGER NOT NULL CHECK(phase BETWEEN 0 AND 4)) STRICT;
CREATE TABLE command_receipt(world_id TEXT NOT NULL REFERENCES world_session, command_id TEXT NOT NULL, fingerprint TEXT NOT NULL CHECK(length(fingerprint)=64), status TEXT NOT NULL CHECK(status IN ('APPLIED','REJECTED')), reason TEXT, PRIMARY KEY(world_id,command_id), CHECK((status='REJECTED')=(reason IS NOT NULL))) STRICT;
CREATE TABLE domain_fact(world_id TEXT NOT NULL REFERENCES world_session, fact_id TEXT NOT NULL, command_id TEXT NOT NULL, source_realm TEXT NOT NULL, event_kind TEXT NOT NULL, event_version TEXT NOT NULL, source_id TEXT NOT NULL, commit_sequence INTEGER NOT NULL CHECK(commit_sequence>0), PRIMARY KEY(world_id,fact_id), UNIQUE(world_id,commit_sequence), FOREIGN KEY(world_id,command_id) REFERENCES command_receipt) STRICT;
CREATE TABLE causal_link(world_id TEXT NOT NULL, cause_ref TEXT NOT NULL, effect_ref TEXT NOT NULL, PRIMARY KEY(world_id,cause_ref,effect_ref), FOREIGN KEY(world_id,cause_ref) REFERENCES domain_fact, FOREIGN KEY(world_id,effect_ref) REFERENCES domain_fact, CHECK(cause_ref<>effect_ref)) STRICT;
CREATE TRIGGER causal_order BEFORE INSERT ON causal_link WHEN (SELECT commit_sequence FROM domain_fact WHERE world_id=NEW.world_id AND fact_id=NEW.cause_ref)>=(SELECT commit_sequence FROM domain_fact WHERE world_id=NEW.world_id AND fact_id=NEW.effect_ref) BEGIN SELECT RAISE(ABORT,'causal order'); END;
CREATE TRIGGER applied_fact BEFORE INSERT ON domain_fact WHEN NOT EXISTS(SELECT 1 FROM command_receipt WHERE world_id=NEW.world_id AND command_id=NEW.command_id AND status='APPLIED') BEGIN SELECT RAISE(ABORT,'no applied receipt'); END;
CREATE TABLE scheduled_event(world_id TEXT NOT NULL REFERENCES world_session, command_id TEXT NOT NULL, due_tick INTEGER NOT NULL CHECK(due_tick>=0), phase INTEGER NOT NULL CHECK(phase BETWEEN 0 AND 4), priority INTEGER NOT NULL, sequence INTEGER NOT NULL CHECK(sequence>=0), body TEXT NOT NULL, fingerprint TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('PENDING','COMPLETED','REJECTED')), PRIMARY KEY(world_id,command_id), UNIQUE(world_id,sequence)) STRICT;
CREATE INDEX due_order ON scheduled_event(world_id,status,due_tick,phase,priority,sequence,command_id);
CREATE TRIGGER future_work BEFORE INSERT ON scheduled_event WHEN EXISTS(SELECT 1 FROM world_session w WHERE w.world_id=NEW.world_id AND (NEW.due_tick<w.tick OR (NEW.due_tick=w.tick AND NEW.phase<=w.phase))) BEGIN SELECT RAISE(ABORT,'not future'); END;
CREATE TRIGGER immutable_receipt BEFORE UPDATE ON command_receipt BEGIN SELECT RAISE(ABORT,'immutable receipt'); END;
CREATE TRIGGER no_delete_receipt BEFORE DELETE ON command_receipt BEGIN SELECT RAISE(ABORT,'immutable receipt'); END;
CREATE TRIGGER immutable_fact BEFORE UPDATE ON domain_fact BEGIN SELECT RAISE(ABORT,'immutable fact'); END;
CREATE TRIGGER no_delete_fact BEFORE DELETE ON domain_fact BEGIN SELECT RAISE(ABORT,'immutable fact'); END;
"""

def connect(path):
    db = sqlite3.connect(path, isolation_level=None, timeout=.1)
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('PRAGMA synchronous=FULL')
    return db


def init(db):
    db.executescript(SCHEMA)
    for table, key, states, end, _ in REGISTRY.values():
        allowed = ','.join("'" + s + "'" for s in (*states, end, 'CANCELLED'))
        db.execute(f"CREATE TABLE {table}(world_id TEXT NOT NULL REFERENCES world_session,{key} TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ({allowed})),deadline INTEGER NOT NULL CHECK(deadline>=0),PRIMARY KEY(world_id,{key})) STRICT")
    db.execute("INSERT INTO world_session VALUES('w',0,0),('other',0,0)")
    for table, key, states, _, _ in REGISTRY.values():
        db.execute(f'INSERT INTO {table} VALUES(?,?,?,?)', ('w','a',states[0],2))
        db.execute(f'INSERT INTO {table} VALUES(?,?,?,?)', ('other','b',states[0],2))


def envelope(world, realm, kind, version, payload):
    spec = REGISTRY.get((realm,kind,version))
    if not spec or type(payload) is not dict or set(payload) != {spec[1]} or type(payload[spec[1]]) is not str or not payload[spec[1]]:
        raise ValueError('unsupported schema')
    body = json.dumps(dict(world=world,realm=realm,kind=kind,version=version,payload=payload),sort_keys=True,separators=(',',':'),ensure_ascii=True)
    return body, hashlib.sha256(body.encode('ascii')).hexdigest()


def schedule(db, world, cid, tick, phase, seq, realm, kind, payload, priority=0):
    body, digest = envelope(world,realm,kind,'1',payload)
    db.execute('INSERT INTO scheduled_event VALUES(?,?,?,?,?,?,?,?,?)',(world,cid,tick,phase,priority,seq,body,digest,'PENDING'))


def dispatch(db, world, cid, fault=False):
    db.execute('BEGIN IMMEDIATE')
    try:
        row=db.execute('SELECT due_tick,phase,body,fingerprint,status FROM scheduled_event WHERE world_id=? AND command_id=?',(world,cid)).fetchone()
        if row is None:
            raise ValueError('unknown schedule')
        due,phase,body,digest,status=row
        env=json.loads(body)
        canonical, expected=envelope(env['world'],env['realm'],env['kind'],env['version'],env['payload'])
        if canonical!=body or expected!=digest or env['world']!=world:
            raise ValueError('fingerprint mismatch')
        old=db.execute('SELECT fingerprint,status,reason FROM command_receipt WHERE world_id=? AND command_id=?',(world,cid)).fetchone()
        if old:
            if old[0]!=digest:
                raise ValueError('command identity conflict')
            db.commit()
            return old[1:]
        clock=db.execute('SELECT tick,phase FROM world_session WHERE world_id=?',(world,)).fetchone()
        if status!='PENDING' or clock<(due,phase):
            raise ValueError('not due')
        table,key,states,end,event=REGISTRY[(env['realm'],env['kind'],env['version'])]
        target=env['payload'][key]
        obj=db.execute(f'SELECT status,deadline FROM {table} WHERE world_id=? AND {key}=?',(world,target)).fetchone()
        ok=obj is not None and obj[0] in states and obj[1]<=clock[0]
        result,reason=('APPLIED',None) if ok else ('REJECTED','OWNER_GUARD')
        if ok:
            db.execute(f'UPDATE {table} SET status=? WHERE world_id=? AND {key}=?',(end,world,target))
        if fault:
            raise RuntimeError('injected interruption')
        db.execute('INSERT INTO command_receipt VALUES(?,?,?,?,?)',(world,cid,digest,result,reason))
        if ok:
            seq=db.execute('SELECT coalesce(max(commit_sequence),0)+1 FROM domain_fact WHERE world_id=?',(world,)).fetchone()[0]
            db.execute('INSERT INTO domain_fact VALUES(?,?,?,?,?,?,?,?)',(world,'fact:'+cid,cid,env['realm'],event,'1',target,seq))
        db.execute('UPDATE scheduled_event SET status=? WHERE world_id=? AND command_id=?',('COMPLETED' if ok else 'REJECTED',world,cid))
        db.commit()
        return result,reason
    except BaseException:
        db.rollback()
        raise


def qualify(path):
    db=connect(path); init(db); passed=[]
    def ck(name,value):
        assert value,name
        passed.append(name)
    def reject(name,fn,errors=(ValueError,sqlite3.IntegrityError)):
        try: fn()
        except errors: passed.append(name)
        else: raise AssertionError(name)
    count=lambda t: db.execute('SELECT count(*) FROM '+t).fetchone()[0]
    for i,((realm,kind,_),(table,key,states,end,event)) in enumerate(REGISTRY.items(),1):
        schedule(db,'w',str(i),2,2,i,realm,kind,{key:'a'})
    schedule(db,'w','missing',2,2,4,'PA','ExpireTask',{'task_id':'b'})
    schedule(db,'w','again',2,2,5,'PA','ExpireTask',{'task_id':'a'})
    reject('same phase scheduling',lambda:schedule(db,'w','bad',0,0,9,'PA','ExpireTask',{'task_id':'a'}))
    reject('unknown schema',lambda:envelope('w','PA','Unknown','1',{}))
    reject('unknown version',lambda:envelope('w','PA','ExpireTask','2',{'task_id':'a'}))
    reject('extra key',lambda:envelope('w','PA','ExpireTask','1',{'task_id':'a','admin':True}))
    reject('missing key',lambda:envelope('w','PA','ExpireTask','1',{}))
    reject('wrong type',lambda:envelope('w','PA','ExpireTask','1',{'task_id':True}))
    reject('duplicate sequence',lambda:schedule(db,'w','dup',2,2,1,'PA','ExpireTask',{'task_id':'a'}))
    reject('foreign world',lambda:schedule(db,'missing','dup',2,2,9,'PA','ExpireTask',{'task_id':'a'}))
    reject('not due',lambda:dispatch(db,'w','1'))
    db.execute("UPDATE world_session SET tick=2,phase=2 WHERE world_id='w'")
    ck('stable due ordering',db.execute("SELECT command_id FROM scheduled_event WHERE world_id='w' AND status='PENDING' ORDER BY due_tick,phase,priority,sequence,command_id").fetchall()==[(x,) for x in ('1','2','3','missing','again')])
    reject('interrupted owner mutation',lambda:dispatch(db,'w','1',True),(RuntimeError,))
    ck('rollback state',db.execute("SELECT status FROM task WHERE world_id='w' AND task_id='a'").fetchone()==('OPEN',))
    ck('rollback receipt and fact',count('command_receipt')==0 and count('domain_fact')==0)
    ck('rollback queue',db.execute("SELECT status FROM scheduled_event WHERE command_id='1'").fetchone()==('PENDING',))
    for i,((realm,kind,_),(table,key,states,end,event)) in enumerate(REGISTRY.items(),1):
        ck(kind+' applied',dispatch(db,'w',str(i))==('APPLIED',None))
        ck(kind+' state',db.execute(f'SELECT status FROM {table} WHERE world_id=? AND {key}=?',('w','a')).fetchone()==(end,))
        ck(kind+' replay',dispatch(db,'w',str(i))==('APPLIED',None))
    ck('three facts only',count('domain_fact')==3)
    ck('foreign target rejected',dispatch(db,'w','missing')==('REJECTED','OWNER_GUARD'))
    ck('already terminal rejected',dispatch(db,'w','again')==('REJECTED','OWNER_GUARD'))
    ck('rejected replay',dispatch(db,'w','missing')==('REJECTED','OWNER_GUARD'))
    ck('no false success fact',count('domain_fact')==3 and count('command_receipt')==5)
    reject('rejected command fact',lambda:db.execute("INSERT INTO domain_fact VALUES('w','false','missing','PA','TaskExpired','1','b',4)"))
    db.execute("INSERT INTO causal_link VALUES('w','fact:1','fact:2'),('w','fact:1','fact:3'),('w','fact:2','fact:3')")
    ck('multiple causes',count('causal_link')==3)
    reject('reverse causal edge',lambda:db.execute("INSERT INTO causal_link VALUES('w','fact:3','fact:1')"))
    reject('self causal edge',lambda:db.execute("INSERT INTO causal_link VALUES('w','fact:1','fact:1')"))
    reject('missing causal fact',lambda:db.execute("INSERT INTO causal_link VALUES('w','unknown','fact:1')"))
    reject('receipt update',lambda:db.execute("UPDATE command_receipt SET reason='fake' WHERE command_id='1'"))
    reject('fact delete',lambda:db.execute("DELETE FROM domain_fact WHERE fact_id='fact:3'"))
    db.execute("UPDATE scheduled_event SET fingerprint=? WHERE command_id='1'",('0'*64,))
    reject('tampered fingerprint',lambda:dispatch(db,'w','1'))
    db.execute("UPDATE scheduled_event SET fingerprint=(SELECT fingerprint FROM command_receipt WHERE command_id='1') WHERE command_id='1'")
    body,digest=envelope('w','PA','ExpireTask','1',{'task_id':'other'})
    db.execute("UPDATE scheduled_event SET body=?,fingerprint=? WHERE command_id='1'",(body,digest))
    reject('same command different payload',lambda:dispatch(db,'w','1'))
    db.close(); db=connect(path)
    ck('durable reopen',count('domain_fact')==3 and count('command_receipt')==5)
    ck('integrity check',db.execute('PRAGMA integrity_check').fetchone()==('ok',))
    ck('foreign key check',db.execute('PRAGMA foreign_key_check').fetchall()==[])
    db.close()
    return passed

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        a=qualify(Path(d)/'a.sqlite'); b=qualify(Path(d)/'b.sqlite')
        assert a==b
        print(json.dumps({'sqlite':sqlite3.sqlite_version,'checks_per_run':len(a),'runs':2,'results':a},indent=2))
