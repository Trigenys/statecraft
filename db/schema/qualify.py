"""D04 candidate migration runner and native schema fixtures; no production enablement."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import tempfile

SUBSET = {'character_psychology','character_trait_state','relationship','command_receipt','memory','causal_link','scheduled_event','world_session','domain_fact','rule_version','character','actor_observation','information_claim','world_country','country_pack_manifest','publication'}


def scripts(root, subset=False):
    a=(root/'001_baseline.sql').read_text(); b=(root/'002_indexes.sql').read_text()
    if subset:
        a='\n\n'.join(s for s in a.split('\n\n') if s.startswith('CREATE TABLE') and re.match(r'^CREATE TABLE "([^"]+)"',s)[1] in SUBSET)+'\n\n'+'\n'.join(s for s in a.splitlines() if s.startswith('CREATE TRIGGER') and re.search(r' ON "([^"]+)"',s)[1] in SUBSET)+'\n'
        b='\n'.join(s for s in b.splitlines() if s.startswith('CREATE ') and re.search(r' ON "([^"]+)"',s)[1] in SUBSET)+'\n'
    return [a,b]


def connect(path):
    db=sqlite3.connect(path,isolation_level=None,timeout=2)
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('PRAGMA synchronous=FULL')
    return db


def statements(script):
    buf=''
    for line in script.splitlines(keepends=True):
        buf+=line
        if sqlite3.complete_statement(buf):
            yield buf; buf=''
    if buf.strip(): raise ValueError('incomplete SQL')


def sha(s): return hashlib.sha256(s.encode()).hexdigest()


def migrate(db, sql, target=2, inject=False):
    if db.in_transaction: raise ValueError('external transaction forbidden')
    if not db.execute('PRAGMA foreign_keys').fetchone()[0]: raise ValueError('foreign keys disabled')
    db.execute('BEGIN IMMEDIATE')
    try:
        current=db.execute('PRAGMA user_version').fetchone()[0]
        if not 0<=current<=target<=len(sql): raise ValueError('unsupported version or downgrade')
        if current==0:
            if db.execute("SELECT 1 FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").fetchone(): raise ValueError('unversioned nonempty database')
            db.execute('CREATE TABLE _schema_migration(version INTEGER PRIMARY KEY, digest TEXT NOT NULL) STRICT')
        else:
            history=db.execute('SELECT version,digest FROM _schema_migration ORDER BY version').fetchall()
            if history!=[(i,sha(sql[i-1])) for i in range(1,current+1)]: raise ValueError('migration history mismatch')
        for version in range(current+1,target+1):
            for i,stmt in enumerate(statements(sql[version-1])):
                db.execute(stmt)
                if inject and i==0: raise RuntimeError('migration interruption')
            db.execute('INSERT INTO _schema_migration VALUES(?,?)',(version,sha(sql[version-1])))
            db.execute(f'PRAGMA user_version={version}')
        if db.execute('PRAGMA foreign_key_check').fetchall(): raise ValueError('foreign key violation')
        db.commit()
    except BaseException:
        db.rollback(); raise


def seed(db):
    db.execute('BEGIN IMMEDIATE')
    try:
        db.executemany('INSERT INTO world_session VALUES(?,?,?,?,?)',[(w,0,'DUE_AUTHORITY','42','fixture-1') for w in ('w','other')])
        db.executemany('INSERT INTO character VALUES(?,?,?,?)',[('w','a','CITIZEN','ALIVE'),('w','b','ACTIVIST','ALIVE'),('other','c','CITIZEN','ALIVE')])
        db.execute('INSERT INTO relationship VALUES(?,?,?,?,?,?,?,?)',('w','a','b',0,50,50,50,50))
        db.execute('INSERT INTO publication VALUES(?,?,?,?)',('w','p',0,'PUBLIC'))
        db.execute('INSERT INTO information_claim VALUES(?,?,?,?,?,?,?)',('w','claim','ASSERTION','0.5','{"kind":"UNKNOWN"}','p',None))
        db.execute('INSERT INTO actor_observation VALUES(?,?,?,?,?,?,?)',('w','obs',0,'PUBLIC','a','claim',None))
        db.execute('INSERT INTO memory VALUES(?,?,?,?,?,?)',('w','mem',0,50,'a','obs'))
        db.execute('INSERT INTO character_psychology VALUES('+','.join('?'*21)+')',('w','a','OCEAN-v4','INTJ',50,50,50,50,50,50,50,50,70,70,0,0,None,0,0,0,0))
        db.executemany('INSERT INTO character_trait_state VALUES(?,?,?,?,?,?)',[('w','a',d,50,0,0) for d in ('openness','conscientiousness','extraversion','agreeableness','neuroticism')])
        db.execute('INSERT INTO command_receipt VALUES(?,?,?,?,?,?)',('w','r','fixture-digest','APPLIED',None,0))
        db.commit()
    except BaseException:
        db.rollback(); raise


def full_schema_audit(db, root):
    """Native structural/DML compilation coverage, not semantic acceptance."""
    expected = json.loads((root/'schema-summary.json').read_text())
    def require(value, label):
        if not value:
            raise AssertionError(label)
    def qi(name):
        return '"' + name.replace('"', '""') + '"'
    def pragma(kind, name):
        return db.execute(f'PRAGMA {kind}({qi(name)})').fetchall()

    tables = sorted(r[0] for r in db.execute(
        "SELECT name FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='_schema_migration'"))
    require(len(tables) == expected['relations'], 'domain table count')
    require(db.execute('PRAGMA foreign_keys').fetchone() == (1,), 'FK enforcement')
    columns, keys, prefixes, foreign_keys = {}, {}, {}, {}
    for table in tables:
        info = pragma('table_info', table)
        columns[table] = {r[1]: r for r in info}
        pk = tuple(r[1] for r in sorted((r for r in info if r[5]), key=lambda r: r[5]))
        require(bool(pk), f'{table}: primary key missing')
        keys[table] = {pk}
        prefixes[table] = {pk}
        for idx in pragma('index_list', table):
            if idx[4]:  # partial indexes cannot guarantee general FK lookup coverage
                continue
            fields = tuple(r[2] for r in pragma('index_info', idx[1]))
            if not fields or any(f is None for f in fields):
                continue
            prefixes[table].add(fields)
            if idx[2]:
                keys[table].add(fields)
        groups = {}
        for row in pragma('foreign_key_list', table):
            groups.setdefault(row[0], []).append(row)
        foreign_keys[table] = [sorted(rows, key=lambda row: row[1]) for rows in groups.values()]

    explicit_indexes = db.execute("SELECT count(*) FROM sqlite_schema WHERE type='index' AND sql IS NOT NULL").fetchone()[0]
    triggers = {r[0] for r in db.execute("SELECT name FROM sqlite_schema WHERE type='trigger'")}
    require(sum(len(c) for c in columns.values()) == expected['physicalColumns'], 'column count')
    require(sum(len(f) for f in foreign_keys.values()) == expected['foreignKeys'], 'FK count')
    require(explicit_indexes == expected['indexes'], 'index count')
    require(len(triggers) == expected['triggers'], 'trigger count')
    blocked = {t for t in tables if f'unqualified_{t}_insert' in triggers}
    require(len(blocked) == expected['blockedTables'], 'blocked table count')
    require(all(f'unqualified_{t}_update' in triggers for t in blocked), 'missing update guard')
    required_edges, coverage = [], []
    for table in tables:
        q = qi(table)
        column = next(iter(columns[table]))
        # EXPLAIN compiles each DML statement without executing any write.
        # This exposes native FK mismatch errors even when the database is empty.
        for statement in (f'INSERT INTO {q} DEFAULT VALUES',
                          f'UPDATE {q} SET {qi(column)}={qi(column)} WHERE 0',
                          f'DELETE FROM {q} WHERE 0'):
            require(bool(db.execute('EXPLAIN ' + statement).fetchall()), f'{table}: DML compilation')
        for rows in foreign_keys[table]:
            parent = rows[0][2]
            local = tuple(row[3] for row in rows)
            remote = tuple(row[4] for row in rows)
            require(parent in keys and remote in keys[parent], f'{table}: invalid FK parent key {parent} {remote}')
            require(any(k[:len(local)] == local for k in prefixes[table]), f'{table}: unindexed FK {local}')
            if all(columns[table][c][3] or columns[table][c][5] for c in local):
                required_edges.append((table, parent))
        coverage.append({'table':table, 'columns':len(columns[table]),
                         'foreign_keys':len(foreign_keys[table]), 'dml_compiled':3,
                         'direct_write_guard':table in blocked})

    # A required FK to a blocked parent makes fresh inserts transitively unavailable.
    # This is a conservative structural dependency classification, not a feature decision.
    unavailable = set(blocked)
    reasons = {}
    while True:
        before = len(unavailable)
        for child, parent in required_edges:
            if parent in unavailable and child not in unavailable:
                unavailable.add(child)
                reasons[child] = parent
        if before == len(unavailable):
            break
    return {'domain_tables':len(tables), 'columns':sum(len(c) for c in columns.values()),
            'foreign_keys':sum(len(f) for f in foreign_keys.values()),
            'indexed_foreign_keys':sum(len(f) for f in foreign_keys.values()),
            'explicit_indexes':explicit_indexes, 'triggers':len(triggers),
            'dml_compilation_checks':3*len(tables),
            'directly_blocked':sorted(blocked),
            'required_dependency_blocked':dict(sorted(reasons.items())),
            'not_blocked_by_required_fk':sorted(set(tables)-unavailable),
            'coverage':coverage,
            'limits':'Native DML preparation only; no full-row behavioral coverage, owner contract acceptance, or production readiness.'}


def qualify(root,subset=False):
    sql=scripts(root,subset); out=[]
    def ck(name,v): assert v,name; out.append(name)
    def reject(name,fn,errors=(sqlite3.IntegrityError,),message=None):
        try: fn()
        except errors as e:
            if message is not None: assert message in str(e),(name,str(e))
            out.append(name)
        else: raise AssertionError(name)
    with tempfile.TemporaryDirectory() as td:
        d=Path(td); db=connect(d/'old.sqlite'); migrate(db,sql,1); seed(db)
        ck('v1 created',db.execute('PRAGMA user_version').fetchone()==(1,))
        ck('v1 seed OCEAN count',db.execute('SELECT count(*) FROM character_trait_state').fetchone()==(5,))
        old=db.execute('SELECT count(*) FROM sqlite_schema WHERE type="index" AND name NOT LIKE "sqlite_%"').fetchone()[0]
        reject('migration rollback injected',lambda:migrate(db,sql,2,True),(RuntimeError,))
        ck('version rollback',db.execute('PRAGMA user_version').fetchone()==(1,))
        ck('index rollback',db.execute('SELECT count(*) FROM sqlite_schema WHERE type="index" AND name NOT LIKE "sqlite_%"').fetchone()[0]==old)
        migrate(db,sql); ck('v1 to v2',db.execute('PRAGMA user_version').fetchone()==(2,))
        ck('seed retained',db.execute('SELECT count(*) FROM character_trait_state').fetchone()==(5,))
        migrate(db,sql); ck('idempotent migration',db.execute('SELECT count(*) FROM _schema_migration').fetchone()==(2,))
        reject('downgrade rejected',lambda:migrate(db,sql,1),(ValueError,))
        reject('modified migration rejected',lambda:migrate(db,[sql[0]+'\n',sql[1]]),(ValueError,))
        direct=connect(d/'new.sqlite'); migrate(direct,sql); seed(direct)
        ck('direct vs incremental schema',db.execute('SELECT type,name,sql FROM sqlite_schema ORDER BY type,name').fetchall()==direct.execute('SELECT type,name,sql FROM sqlite_schema ORDER BY type,name').fetchall())
        ck('seed deterministic',list(db.iterdump())==list(direct.iterdump()))
        ck('tables',db.execute("SELECT count(*) FROM sqlite_schema WHERE type='table'").fetchone()[0]==(17 if subset else 151))
        ck('indexes',db.execute("SELECT count(*) FROM sqlite_schema WHERE type='index' AND name LIKE 'ix_%'").fetchone()[0]==(16 if subset else 223))
        ck('foreign keys enabled',db.execute('PRAGMA foreign_keys').fetchone()==(1,))
        ck('foreign keys valid',db.execute('PRAGMA foreign_key_check').fetchall()==[])
        ck('integrity',db.execute('PRAGMA integrity_check').fetchone()==('ok',))
        ck('all tables strict',all(x[-1]==1 for x in db.execute('PRAGMA table_list') if x[2]=='table' and not x[1].startswith('sqlite_')))
        ck('trait projection not stored','traits' not in [r[1] for r in db.execute('PRAGMA table_info(character)')])
        reject('invalid phase',lambda:db.execute("INSERT INTO world_session VALUES('bad',0,'X','1','v')"))
        reject('negative clock',lambda:db.execute("INSERT INTO world_session VALUES('bad',-1,'DUE_AUTHORITY','1','v')"))
        reject('empty identity',lambda:db.execute("INSERT INTO world_session VALUES('',0,'DUE_AUTHORITY','1','v')"))
        reject('noninteger clock',lambda:db.execute("INSERT INTO world_session VALUES('bad',1.5,'DUE_AUTHORITY','1','v')"))
        reject('duplicate character',lambda:db.execute("INSERT INTO character VALUES('w','a','CITIZEN','ALIVE')"))
        reject('unknown world',lambda:db.execute("INSERT INTO character VALUES('unknown','a','CITIZEN','ALIVE')"))
        reject('unknown origin',lambda:db.execute("INSERT INTO character VALUES('w','c','KING','ALIVE')"))
        reject('self relationship',lambda:db.execute("INSERT INTO relationship VALUES('w','a','a',0,50,50,50,50)"))
        reject('cross world relationship',lambda:db.execute("INSERT INTO relationship VALUES('w','a','c',0,50,50,50,50)"))
        reject('relation out of bounds',lambda:db.execute("UPDATE relationship SET base_trust=101"))
        reject('trait duplicate',lambda:db.execute("INSERT INTO character_trait_state VALUES('w','a','openness',50,0,0)"))
        reject('unknown trait',lambda:db.execute("INSERT INTO character_trait_state VALUES('w','a','caution',50,0,0)"))
        reject('trait range',lambda:db.execute("UPDATE character_trait_state SET value=100"))
        reject('trait evidence range',lambda:db.execute("UPDATE character_trait_state SET evidence=1201"))
        reject('plasticity range',lambda:db.execute("UPDATE character_psychology SET plasticity=86"))
        reject('observation with no source',lambda:db.execute("INSERT INTO actor_observation VALUES('w','bad',0,'PUBLIC','a',NULL,NULL)"))
        reject('observation with two sources',lambda:db.execute("INSERT INTO actor_observation VALUES('w','bad',0,'PUBLIC','a','claim','fact')"))
        reject('memory different observer',lambda:db.execute("INSERT INTO memory VALUES('w','bad',0,50,'b','obs')"))
        reject('memory out of bounds',lambda:db.execute("UPDATE memory SET significance=101"))
        reject('invalid JSON',lambda:db.execute("UPDATE information_claim SET source_ref='{'"))
        reject('invalid decimal',lambda:db.execute("UPDATE information_claim SET confidence='1e-1'"))
        reject('invalid receipt',lambda:db.execute("INSERT INTO command_receipt VALUES('w','bad','digest','REJECTED',NULL,0)"))
        reject('receipt immutable update',lambda:db.execute("UPDATE command_receipt SET committed_at=1"))
        reject('receipt immutable delete',lambda:db.execute("DELETE FROM command_receipt"))
        # Explicit insert guard must work with either recursive-trigger setting.
        for recursive in (0,1):
            db.execute(f'PRAGMA recursive_triggers={recursive}')
            for clause in ('','OR REPLACE','OR IGNORE','OR FAIL','OR ROLLBACK'):
                reject(f'receipt conflicting insert {recursive} {clause or "plain"}',
                       lambda c=clause:db.execute(f"INSERT {c} INTO command_receipt VALUES('w','r','changed','APPLIED',NULL,1)"),
                       message='IMMUTABLE:command_receipt')
            reject(f'receipt conflicting upsert {recursive}',
                   lambda:db.execute("INSERT INTO command_receipt VALUES('w','r','changed','APPLIED',NULL,1) ON CONFLICT(world_id,command_id) DO UPDATE SET committed_at=1"),
                   message='IMMUTABLE:command_receipt')
            ck(f'receipt unchanged {recursive}',db.execute("SELECT payload_fingerprint,committed_at FROM command_receipt WHERE world_id='w' AND command_id='r'").fetchone()==('fixture-digest',0))
        db.execute('PRAGMA recursive_triggers=ON')
        db.execute("INSERT INTO command_receipt VALUES('other','r','other-digest','APPLIED',NULL,0)")
        ck('receipt same id in different world allowed',db.execute("SELECT count(*) FROM command_receipt WHERE command_id='r'").fetchone()==(2,))
        reject('causal missing endpoints',lambda:db.execute("INSERT INTO causal_link VALUES('w','a','b','CAUSE',NULL,NULL,NULL)"))
        for (name,) in db.execute("SELECT name FROM sqlite_schema WHERE type='trigger' AND name LIKE 'unqualified_%_insert' ORDER BY name"):
            table=name.removeprefix('unqualified_').removesuffix('_insert')
            reject('blocked '+table,lambda t=table:db.execute(f'INSERT INTO "{t}" DEFAULT VALUES'),message='D04_UNQUALIFIED:'+table)
        db.close(); db=connect(d/'old.sqlite'); ck('durable reopen',db.execute('SELECT count(*) FROM character_trait_state').fetchone()==(5,))
        ck('reopened integrity',db.execute('PRAGMA integrity_check').fetchone()==('ok',))
        audit = None if subset else full_schema_audit(db, root)
        db.close(); direct.close()
        unknown=connect(d/'unknown.sqlite'); unknown.execute('CREATE TABLE foreign_data(id INTEGER)'); reject('unversioned nonempty rejected',lambda:migrate(unknown,sql),(ValueError,)); unknown.close()
    return {'sqlite':sqlite3.sqlite_version,'mode':'dependency-closed 16-table subset' if subset else 'full schema','schema_sha256':[sha(s) for s in sql],'checks':len(out),'results':out,**({'native_schema_audit':audit} if audit is not None else {}),'limits':'Synthetic data and candidate SQL only. No country qualification, production owner API, platform qualification, full D05 invariants or crash proof.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--schema-dir',type=Path,default=Path(__file__).resolve().parent); p.add_argument('--subset',action='store_true'); a=p.parse_args()
    print(json.dumps(qualify(a.schema_dir,a.subset),indent=2))
