"""Same committed economy, multiple real owner executions, no live mutations."""
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from counterfactual_reference import compare
from qualify_political_economy_reference import run
from runtime_reference import tx
from snapshot_reference import digest, snapshot
from unified_reference import cash_total

METRICS = {
    'food_price_cheap': lambda p: p['food_price']['cheap'],
    'food_units': lambda p: sum(p['food_sold'].values()),
    'unmet_food': lambda p: p['unmet'],
    'subsidy_minor_units': lambda p: p['subsidy'],
}


def reject(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('expected rejection')


def drain(db, kernel, inject_fault=False):
    opening = cash_total(db)
    outcomes = {}
    while kernel.pending(db,'w'):
        sid,tick,phase,*_ = kernel.pending(db,'w')[0]
        kernel.advance(db,'w',tick,phase)
        e,_ = kernel.read(db,'w',sid)
        if inject_fault and e.kind == 'DecideFuelSubsidy':
            before = digest(db)
            try:
                kernel.dispatch(db,'w',sid,True)
            except RuntimeError as exc:
                assert str(exc) == 'injected'
            else:
                raise AssertionError('expected injected failure')
            assert digest(db) == before
        outcome = kernel.dispatch(db,'w',sid)
        outcomes[e.kind] = outcome
        before = digest(db)
        assert kernel.dispatch(db,'w',sid) == ('REPLAY' if outcome=='APPLIED' else 'REPLAY_REJECTED')
        assert digest(db) == before
        assert cash_total(db) == opening
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    return outcomes


def experiment(shock, reverse=False):
    arms, evidence = {}, {}
    budgets = [('funded','12.00'),('constrained','1.00'),('near_limit','11.99')]
    if reverse:
        budgets.reverse()

    def at_period(source,kernel,tick):
        if tick != 22:
            return
        source_before = digest(source)
        with snapshot(source) as (origin, fork):
            assert origin == source_before
            evidence['origin'] = origin
            for name,budget in budgets:
                with fork() as db:
                    assert digest(db) == origin
                    # Explicit fictional experiment parameter only, not a
                    # player action or source-world fiscal authority.
                    with tx(db):
                        db.execute('UPDATE appropriation SET "limit"=? WHERE world_id=? AND appropriation_id=?',
                                   (budget,'w','fuel-response'))
                    outcomes = drain(db,kernel,inject_fault=name=='funded' and shock)
                    arms[name] = {t:json.loads(raw) for t,raw in db.execute(
                        'SELECT tick,evidence FROM r03_unified_period WHERE world_id=? AND tick IN (22,23)',('w',))}
                    # Other logical world in the same save is not involved.
                    assert db.execute("SELECT * FROM world_session WHERE world_id='other'").fetchall() == source.execute(
                        "SELECT * FROM world_session WHERE world_id='other'").fetchall()
                    evidence[name] = {'terminal':digest(db),'decision':outcomes.get('DecideFuelSubsidy'),
                                      'subsidy':arms[name][23]['subsidy']}
                assert digest(source) == source_before
            # New branch remains identical after all sibling arms ran.
            with fork() as db:
                assert digest(db) == origin
        assert digest(source) == source_before

    periods,_ = run(shock,'12.00',crises=True,after_period=at_period)
    assert arms['funded'][23] == periods[2]
    assert all(rows[22] == periods[1] for rows in arms.values())
    report = compare(arms,'constrained',23,1,METRICS)
    if shock:
        assert evidence['funded']['decision'] == 'APPLIED' and evidence['funded']['subsidy'] == 1200
        for name in ('constrained','near_limit'):
            assert evidence[name]['decision'] == 'REJECTED' and evidence[name]['subsidy'] == 0
        assert arms['funded'][23]['food_price']['cheap'] < arms['constrained'][23]['food_price']['cheap']
    else:
        assert all(evidence[n]['decision'] is None and evidence[n]['subsidy']==0 for n,_ in budgets)
        assert all(v['did']=='0' for a in report['arms'].values() for v in a.values())
    return {'comparison':report,'evidence':evidence}


def main():
    db = sqlite3.connect(':memory:', isolation_level=None)
    try:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA recursive_triggers=ON')
        db.execute('CREATE TABLE parent(id INTEGER PRIMARY KEY)')
        db.execute('CREATE TABLE child(id INTEGER REFERENCES parent(id))')
        with snapshot(db) as (origin, fork):
            with fork() as a, fork() as b:
                assert a.execute('PRAGMA recursive_triggers').fetchone()==(1,)
                a.execute('INSERT INTO parent VALUES(1)')
                assert b.execute('SELECT count(*) FROM parent').fetchone()==(0,)
                try:
                    b.execute('INSERT INTO child VALUES(1)')
                except sqlite3.IntegrityError:
                    pass
                else:
                    raise AssertionError('foreign key disabled in branch')
                assert digest(db)==digest(b)==origin
        with tx(db):
            reject(lambda: enter(db))
        db.execute('ATTACH DATABASE ":memory:" AS extra')
        reject(lambda: enter(db))
        db.execute('DETACH DATABASE extra')
        db.execute('CREATE TEMP TABLE scratch(id)')
        reject(lambda: enter(db))
    finally:
        db.close()
    # Existing disk-backed WAL save: committed state may still be in WAL.
    # Anchor must be stable even when the original advances after capture.
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'source.sqlite'
        disk=sqlite3.connect(path,isolation_level=None)
        try:
            disk.execute('PRAGMA foreign_keys=ON')
            assert disk.execute('PRAGMA journal_mode=WAL').fetchone()==('wal',)
            disk.execute('CREATE TABLE state(id INTEGER PRIMARY KEY)')
            disk.execute('INSERT INTO state VALUES(1)')
            with snapshot(disk) as (origin,fork):
                disk.execute('INSERT INTO state VALUES(2)')
                with fork() as arm:
                    assert digest(arm)==origin
                    assert arm.execute('SELECT id FROM state').fetchall()==[(1,)]
                    arm.execute('INSERT INTO state VALUES(3)')
                with fork() as arm:
                    assert arm.execute('SELECT id FROM state').fetchall()==[(1,)]
                assert disk.execute('SELECT id FROM state ORDER BY id').fetchall()==[(1,),(2,)]
        finally:
            disk.close()
        with sqlite3.connect(path) as reopened:
            assert reopened.execute('SELECT id FROM state ORDER BY id').fetchall()==[(1,),(2,)]
    shock=experiment(True)
    assert shock==experiment(True,reverse=True)
    normal=experiment(False)
    assert normal==experiment(False,reverse=True)
    print(json.dumps({'status':'STATECRAFT_SNAPSHOT_FORK_OK','shock':shock,'placebo':normal},indent=2))


def enter(db):
    with snapshot(db):
        pass


if __name__=='__main__':
    main()
