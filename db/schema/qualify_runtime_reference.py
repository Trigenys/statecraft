"""DC-09 reusable kernel qualification independent of the crisis scenario."""
import argparse
import json
import sqlite3

from qualify_roots import Checks, fixture
from qualify_simulation import lift
from runtime_reference import Registry, Kernel, Envelope, Rejected, tx, canonical


def main():
    db=fixture(); c=Checks()
    try:
        lift(db,'scheduled_event')
        with tx(db):
            db.execute("UPDATE world_session SET phase='DUE_AUTHORITY'")
        reg=Registry()
        def valid(p):
            return set(p)=={'id','reject'} and type(p['id']) is str and bool(p['id']) and type(p['reject']) is bool
        def handler(db,e,k):
            db.execute("INSERT INTO publication VALUES(?,?,?,'PUBLIC')",(e.world,e.payload['id'],e.tick))
            if e.payload['reject']: raise Rejected('TEST_POLICY_DENIED')
        reg.register('MO','Publish','1',valid,handler)
        k=Kernel(reg)
        c.reject('duplicate registry key',lambda:reg.register('MO','Publish','1',valid,handler))
        def envelope(id,world='w',tick=20,phase='OWNER_EXECUTION',priority=0,reject=False,kind='Publish',version='1',cause=None):
            return Envelope(world,id,'cmd-'+id,'MO',kind,version,tick,phase,priority,cause,{'id':id,'reject':reject})
        def enqueue(e):
            with tx(db): k.enqueue(db,e)
        c.reject('unknown command',lambda:enqueue(envelope('unknown',kind='Missing')))
        c.reject('unknown version',lambda:enqueue(envelope('unknown',version='2')))
        c.reject('past phase',lambda:enqueue(envelope('past',phase='DUE_AUTHORITY')))
        c.reject('unknown world',lambda:enqueue(envelope('wrong',world='none')))
        c.reject('unknown cause',lambda:enqueue(envelope('cause',cause='missing')))
        c.reject('enqueue outside transaction',lambda:k.enqueue(db,envelope('outside')))
        c.reject('payload rejects integer boolean',lambda:enqueue(Envelope('w','bad','bad','MO','Publish','1',20,'OWNER_EXECUTION',0,None,{'id':'bad','reject':1})))
        enqueue(envelope('later',phase='PUBLICATION_OBSERVATION',priority=-100))
        enqueue(envelope('normal',priority=0))
        enqueue(envelope('first',priority=-1))
        enqueue(envelope('same',priority=0,reject=True))
        enqueue(envelope('normal',world='other'))
        c.ok('phase order before priority and stable sequence',[x[0] for x in k.pending(db,'w')]==['first','normal','same','later'])
        c.reject('early dispatch',lambda:k.dispatch(db,'w','first'))
        c.reject('skip due phase',lambda:k.advance(db,'w',20,'PUBLICATION_OBSERVATION'))
        k.advance(db,'w',20,'OWNER_EXECUTION')
        c.reject('wrong priority order',lambda:k.dispatch(db,'w','normal'))
        c.reject('injected infrastructure fault',lambda:k.dispatch(db,'w','first',True),(RuntimeError,))
        c.ok('fault rolled back receipt and publication',db.execute("SELECT count(*) FROM publication").fetchone()==(0,) and db.execute("SELECT count(*) FROM command_receipt").fetchone()==(0,))
        c.ok('first applied',k.dispatch(db,'w','first')=='APPLIED')
        c.ok('terminal replay',k.dispatch(db,'w','first')=='REPLAY')
        c.ok('normal applied',k.dispatch(db,'w','normal')=='APPLIED')
        c.ok('explicit owner rejection',k.dispatch(db,'w','same')=='REJECTED')
        c.ok('rejection leaves no owner mutation',db.execute("SELECT count(*) FROM publication WHERE publication_id='same'").fetchone()==(0,))
        c.ok('durable rejection reason',db.execute("SELECT status,reason FROM command_receipt WHERE command_id='cmd-same'").fetchone()==('REJECTED','TEST_POLICY_DENIED'))
        c.ok('rejected replay',k.dispatch(db,'w','same')=='REPLAY_REJECTED')
        c.reject('clock cannot regress',lambda:k.advance(db,'w',19,'OWNER_EXECUTION'))
        k.advance(db,'w',20,'PUBLICATION_OBSERVATION')
        c.ok('later phase dispatch',k.dispatch(db,'w','later')=='APPLIED')
        c.ok('other world independent',k.pending(db,'other')[0][0]=='normal')
        k.advance(db,'other',20,'OWNER_EXECUTION')
        c.ok('other world same command id',k.dispatch(db,'other','normal')=='APPLIED')
        with tx(db): db.execute("UPDATE scheduled_event SET priority=5 WHERE world_id='w' AND schedule_id='first'")
        c.reject('terminal fingerprint binds priority',lambda:k.dispatch(db,'w','first'))
        c.ok('only successful owner mutations',db.execute("SELECT count(*) FROM publication").fetchone()==(4,))
        c.ok('no FK violations',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'sqlite':sqlite3.sqlite_version,'checks':len(c.items),'results':c.items,'status':'REFERENCE_KERNEL_ONLY'},indent=2))
    finally: db.close()

if __name__=='__main__': main()
