"""Independent tests for source-bound facts, fanout, no-effect and conditional routing."""
import json
import sqlite3
from qualify_roots import Checks, fixture
from qualify_simulation import lift
from runtime_reference import Registry, Kernel, Envelope, Rejected, tx, canonical
from causal_reference import EventRegistry, PolicyRegistry, Plan, Event


def main():
    db=fixture(); c=Checks()
    try:
        lift(db,'scheduled_event')
        with tx(db): db.execute("UPDATE world_session SET phase='DUE_AUTHORITY'")
        commands=Registry(); events=EventRegistry(); policies=PolicyRegistry(events,max_plans=3)
        def valid(p):
            return set(p)=={'id','severity'} and type(p['id']) is str and bool(p['id']) and type(p['severity']) is int and 0<=p['severity']<=100
        def source(db,e,s):
            return s==e.payload and db.execute("SELECT 1 FROM publication WHERE world_id=? AND publication_id=? AND published_at=?",(e.world,s['id'],e.tick)).fetchone()==(1,)
        events.register('MO','Signal','1','Publish',source)
        c.reject('duplicate event key',lambda:events.register('MO','Signal','1','Publish',source))
        c.reject('unknown policy trigger',lambda:policies.register('bad','1',('MO','Nope','1'),lambda f:[]))
        policies.register('ministry','1',('MO','Signal','1'),lambda f:[Plan('report','PA','Review','1',{'id':f.fact+'-review','severity':f.source['severity']},0,'AUTONOMOUS_INTENT')] if f.source['severity']>=50 else [])
        policies.register('market','1',('MO','Signal','1'),lambda f:[Plan('market','MM','Assess','1',{'id':f.fact+'-market','severity':f.source['severity']},0,'PUBLICATION_OBSERVATION')] if f.source['severity']>=80 else [])
        c.reject('duplicate policy version',lambda:policies.register('ministry','1',('MO','Signal','1'),lambda f:[]))
        def publish(db,e,k):
            db.execute("INSERT INTO publication VALUES(?,?,?,'PUBLIC')",(e.world,e.payload['id'],e.tick))
            if e.payload['id']=='reject': raise Rejected('TEST_REJECT')
            event=events.emit(db,k,e,'f-'+e.payload['id'],'Signal','1',e.payload)
            first=policies.route(db,k,event)
            second=policies.route(db,k,event)
            assert first==second
        def other(db,e,k):
            db.execute("INSERT INTO publication VALUES(?,?,?,'RESTRICTED')",(e.world,e.payload['id'],e.tick))
        commands.register('MO','Publish','1',valid,publish)
        commands.register('PA','Review','1',valid,other)
        commands.register('MM','Assess','1',valid,other)
        k=Kernel(commands)
        def put(id,severity,world='w'):
            with tx(db): k.enqueue(db,Envelope(world,id,'cmd-'+id,'MO','Publish','1',20,'OWNER_EXECUTION',0,None,{'id':id,'severity':severity}))
        for id,level in [('minor',20),('major',90),('middle',55),('reject',90)]: put(id,level)
        put('major',90,'other')
        k.advance(db,'w',20,'OWNER_EXECUTION')
        c.ok('minor signal applied',k.dispatch(db,'w','minor')=='APPLIED')
        c.ok('no effect below thresholds',db.execute("SELECT count(*) FROM scheduled_event WHERE causation_fact_id='f-minor'").fetchone()==(0,))
        c.reject('fault after fanout',lambda:k.dispatch(db,'w','major',True),(RuntimeError,))
        c.ok('fact and proposals rolled back',db.execute("SELECT count(*) FROM domain_fact WHERE fact_id='f-major'").fetchone()==(0,) and db.execute("SELECT count(*) FROM scheduled_event WHERE causation_fact_id='f-major'").fetchone()==(0,))
        c.ok('major signal applied',k.dispatch(db,'w','major')=='APPLIED')
        c.ok('two distinct reactions',db.execute("SELECT count(*) FROM scheduled_event WHERE world_id='w' AND causation_fact_id='f-major'").fetchone()==(2,))
        c.ok('same phase passed rolls to next tick',db.execute("SELECT due_time,phase FROM scheduled_event WHERE world_id='w' AND causation_fact_id='f-major' AND owner_realm='PA'").fetchone()==(21,'AUTONOMOUS_INTENT'))
        c.ok('future phase stays same tick',db.execute("SELECT due_time,phase FROM scheduled_event WHERE world_id='w' AND causation_fact_id='f-major' AND owner_realm='MM'").fetchone()==(20,'PUBLICATION_OBSERVATION'))
        c.ok('replay no additional fanout',k.dispatch(db,'w','major')=='REPLAY' and db.execute("SELECT count(*) FROM scheduled_event WHERE world_id='w' AND causation_fact_id='f-major'").fetchone()==(2,))
        c.ok('middle signal applied',k.dispatch(db,'w','middle')=='APPLIED')
        c.ok('middle generates only one reaction',db.execute("SELECT count(*) FROM scheduled_event WHERE causation_fact_id='f-middle'").fetchone()==(1,))
        c.ok('business rejection',k.dispatch(db,'w','reject')=='REJECTED')
        c.ok('rejection no fact or policy',db.execute("SELECT count(*) FROM domain_fact WHERE fact_id='f-reject'").fetchone()==(0,) and db.execute("SELECT count(*) FROM scheduled_event WHERE causation_fact_id='f-reject'").fetchone()==(0,))
        def forged():
            with tx(db): policies.route(db,k,Event('w','f-major','MO','Signal','1',20,'OWNER_EXECUTION',{'id':'major','severity':1}))
        c.reject('forged event rejected',forged)
        def unreceipted():
            with tx(db): events.emit(db,k,Envelope('w','fake','fake','MO','Publish','1',20,'OWNER_EXECUTION',0,None,{'id':'fake','severity':80}),'fake','Signal','1',{'id':'fake','severity':80})
        c.reject('event without scheduled command',unreceipted)
        c.ok('other world not implicitly processed',db.execute("SELECT count(*) FROM domain_fact WHERE world_id='other'").fetchone()==(0,))
        k.advance(db,'other',20,'OWNER_EXECUTION')
        c.ok('other world independently applied',k.dispatch(db,'other','major')=='APPLIED')
        c.ok('world-specific route identifiers',len({x[0] for x in db.execute("SELECT schedule_id FROM scheduled_event WHERE causation_fact_id='f-major'")})==4)
        k.advance(db,'w',20,'PUBLICATION_OBSERVATION')
        c.ok('market reaction executes',k.dispatch(db,'w',k.pending(db,'w')[0][0])=='APPLIED')
        k.advance(db,'w',21,'AUTONOMOUS_INTENT')
        for _ in range(2): k.dispatch(db,'w',k.pending(db,'w')[0][0])
        c.ok('world drained, independent other queue remains',k.pending(db,'w')==[] and len(k.pending(db,'other'))==2)
        c.ok('no foreign-key violations',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'sqlite':sqlite3.sqlite_version,'checks':len(c.items),'results':c.items,'status':'CAUSAL_REFERENCE_ONLY'},indent=2))
    finally: db.close()

if __name__=='__main__': main()
