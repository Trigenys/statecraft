"""Adversarial qualification of versioned wire format, queue integrity and source provenance."""
import json
from qualify_roots import Checks,fixture
from qualify_simulation import lift
from runtime_reference import Envelope,Rejected,tx,canonical,fingerprint
from causal_reference import EventRegistry
from sealed_command_reference import DDL,PROFILE,StrictRegistry,SealedKernel,wire

def main():
    c=Checks(); db=fixture()
    try:
        lift(db,'scheduled_event');db.executescript(DDL)
        with tx(db):db.execute("UPDATE world_session SET phase='DUE_AUTHORITY'")
        events=EventRegistry(); reg=StrictRegistry()
        def valid(p):
            return set(p)=={'id','mode'} and type(p['id']) is str and bool(p['id']) and p['mode'] in ('ok','wrong-source','reject')
        def source(db,e,s):
            return s=={'relation':'publication','pk':[e.world,e.payload['id']],'published_at':e.tick,'visibility':'PUBLIC'} and db.execute("SELECT published_at,visibility FROM publication WHERE world_id=? AND publication_id=?",tuple(s['pk'])).fetchone()==(s['published_at'],s['visibility'])
        events.register('MO','PublicationCreated','1','Publish',source,command_version='1')
        def handler(db,e,k):
            db.execute("INSERT INTO publication VALUES(?,?,?,'PUBLIC')",(e.world,e.payload['id'],e.tick))
            if e.payload['mode']=='reject':raise Rejected('TEST_REJECTION')
            src={'relation':'publication','pk':[e.world,e.payload['id']],'published_at':e.tick,'visibility':'PUBLIC'}
            if e.payload['mode']=='wrong-source':src['pk']=['other',e.payload['id']]
            events.emit(db,k,e,'fact-'+e.payload['id'],'PublicationCreated','1',src)
        reg.register('MO','Publish','1',valid,handler);reg.register('MO','Publish','2',valid,handler)
        k=SealedKernel(reg)
        def env(id,mode='ok',version='1',world='w',priority=0):
            return Envelope(world,id,'cmd-'+id,'MO','Publish',version,20,'OWNER_EXECUTION',priority,None,{'id':id,'mode':mode})
        def put(e):
            with tx(db):k.enqueue(db,e)
        def change(sql,args=()):
            with tx(db):db.execute(sql,args)
        c.ok('canonical insertion order',wire({'b':[True,None,-1],'a':'value'})=='{"a":"value","b":[true,null,-1]}')
        for value in (1.0,2**63,-2**63-1,{'nested':{1:'bad'}},'é',tuple([1]),{'x':'a'*4097}):
            c.reject('unsupported wire '+repr(value)[:50],lambda value=value:wire(value))
        c.ok('integer boundaries',wire([-2**63,2**63-1])=='[-9223372036854775808,9223372036854775807]')
        put(env('first'));put(env('second'));put(env('reject','reject'));put(env('other','ok',world='other'))
        c.ok('sealed enqueue',db.execute("SELECT count(*) FROM r03_command_seal").fetchone()==(4,))
        c.reject('unknown command edition',lambda:put(env('unknown',version='3')))
        k.advance(db,'w',20,'OWNER_EXECUTION')
        # All mutations are valid SQLite and would otherwise be legal envelopes.
        change("UPDATE scheduled_event SET command_payload=? WHERE world_id='w' AND schedule_id='first'",(canonical({'id':'first','mode':'reject'}),))
        c.reject('pending payload alteration refused',lambda:k.dispatch(db,'w','first'))
        change("UPDATE scheduled_event SET command_payload=? WHERE world_id='w' AND schedule_id='first'",(canonical({'id':'first','mode':'ok'}),))
        change("UPDATE scheduled_event SET priority=-1 WHERE world_id='w' AND schedule_id='second'")
        c.reject('tampered competing priority refused',lambda:k.dispatch(db,'w','first'))
        change("UPDATE scheduled_event SET priority=0 WHERE world_id='w' AND schedule_id='second'")
        change("UPDATE scheduled_event SET sequence=99 WHERE world_id='w' AND schedule_id='second'")
        c.reject('tampered sequence refused',lambda:k.dispatch(db,'w','first'))
        change("UPDATE scheduled_event SET sequence=2 WHERE world_id='w' AND schedule_id='second'")
        change("UPDATE scheduled_event SET status='COMPLETED' WHERE world_id='w' AND schedule_id='first'")
        c.reject('forged terminal state refused',lambda:k.dispatch(db,'w','first'))
        change("UPDATE scheduled_event SET status='PENDING' WHERE world_id='w' AND schedule_id='first'")
        c.reject('fault after source event',lambda:k.dispatch(db,'w','first',True),(RuntimeError,))
        c.ok('fault rolled back owner and fact but not original seal',db.execute("SELECT count(*) FROM publication").fetchone()==(0,) and db.execute("SELECT count(*) FROM domain_fact").fetchone()==(0,) and db.execute("SELECT count(*) FROM r03_command_seal").fetchone()==(4,))
        # Fresh runtime instance proves seal is persisted rather than kept in memory.
        k=SealedKernel(reg)
        c.ok('sealed command applied after recovery',k.dispatch(db,'w','first')=='APPLIED')
        c.ok('receipt replay',k.dispatch(db,'w','first')=='REPLAY')
        c.ok('second applied',k.dispatch(db,'w','second')=='APPLIED')
        c.ok('explicit rejection',k.dispatch(db,'w','reject')=='REJECTED' and k.dispatch(db,'w','reject')=='REPLAY_REJECTED')
        c.ok('fact typed source exact',json.loads(db.execute("SELECT source_ref FROM domain_fact WHERE world_id='w' AND fact_id='fact-first'").fetchone()[0])['source']=={'relation':'publication','pk':['w','first'],'published_at':20,'visibility':'PUBLIC'})
        # New tick: two commands intentionally fail source/producer validation.
        for id,mode,version in [('wrong','wrong-source','1'),('v2','ok','2')]:
            e=Envelope('w',id,'cmd-'+id,'MO','Publish',version,21,'OWNER_EXECUTION',0,None,{'id':id,'mode':mode})
            put(e)
        k.advance(db,'w',21,'OWNER_EXECUTION')
        c.reject('cross-world owner source refused',lambda:k.dispatch(db,'w','wrong'))
        c.ok('no mutation on source failure',not db.execute("SELECT 1 FROM publication WHERE publication_id='wrong'").fetchone())
        # Remove the failed fixture's schedule and seal only in test, to inspect the independent version failure.
        with tx(db):
            db.execute("DELETE FROM r03_command_seal WHERE world_id='w' AND schedule_id='wrong'")
            db.execute("DELETE FROM scheduled_event WHERE world_id='w' AND schedule_id='wrong'")
        c.reject('producer edition mismatch refused',lambda:k.dispatch(db,'w','v2'))
        c.ok('no mutation on producer failure',not db.execute("SELECT 1 FROM publication WHERE publication_id='v2'").fetchone())
        k.advance(db,'other',20,'OWNER_EXECUTION')
        c.ok('world isolated',k.dispatch(db,'other','other')=='APPLIED')
        c.ok('FK integrity',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'status':'FOUNDATION_SUBSET_ONLY','profile':PROFILE,'checks':len(c.items),'results':c.items},indent=2))
    finally:db.close()
if __name__=='__main__':main()
