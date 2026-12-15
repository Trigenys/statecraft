"""Scenario graph qualification against actual Transitions and the owner kernel."""
from copy import deepcopy
from qualify_roots import fixture
from qualify_simulation import lift
from runtime_reference import Registry,Kernel,Envelope,tx,Rejected
from causal_reference import EventRegistry,Plan
from situation_reference import Chart,route
D='crisis.parliament.committee.inquiry.hearing.debate.vote'
T=['MO','Signal','1']
def rules():
    return {
     'government':{'initial':'stable','states':['stable',D,'resolved','escalated'],
       'rules':[{'from':'stable','to':D,'trigger':T,'min':50},
                {'from':D,'to':'resolved','trigger':T,'max':79,'requires':{'economy':'pressure'}},
                {'from':D,'to':'escalated','trigger':T,'min':80,'requires':{'economy':'pressure'}},
                {'from':'resolved','to':D,'trigger':T,'min':50}]},
     'economy':{'initial':'normal','states':['normal','pressure','recovering'],
       'rules':[{'from':'normal','to':'pressure','trigger':T,'min':50},
                {'from':'pressure','to':'recovering','trigger':T,'max':79,'requires':{'government':D}},
                {'from':'recovering','to':'pressure','trigger':T,'min':50}]}}
def rejects(fn):
    try: fn()
    except ValueError: return
    raise AssertionError('expected rejection')
def main():
    c=Chart(rules())
    a=c.initial()
    assert c.step(a,T,20)==a
    b=c.step(a,T,90)
    assert b=={'government':D,'economy':'pressure'}
    assert c.step(b,T,90)=={'government':'escalated','economy':'pressure'}
    resolved=c.step(b,T,60)
    assert resolved=={'government':'resolved','economy':'recovering'}
    assert c.step(resolved,T,90)==b
    assert c.step(b,T,60)==Chart(dict(reversed(list(rules().items())))).step(b,T,60)
    bad=rules(); bad['government']['rules'].append(deepcopy(bad['government']['rules'][0]))
    rejects(lambda:Chart(bad))
    deep='.'.join('s'+str(i) for i in range(32))
    assert Chart({'r':{'initial':'start','states':['start',deep],
         'rules':[{'from':'start','to':deep,'trigger':T}]}}).step({'r':'start'},T,0)=={'r':deep}
    db=fixture()
    try:
        lift(db,'scheduled_event')
        with tx(db): db.execute("UPDATE world_session SET phase='DUE_AUTHORITY'")
        commands=Registry(); events=EventRegistry()
        def valid(p):
            return set(p)=={'id','severity','situation','chart_version'} and type(p['severity']) is int and 0<=p['severity']<=100 and p['chart_version']=='1'
        def source(db,e,s):
            return s==e.payload and db.execute("SELECT 1 FROM publication WHERE world_id=? AND publication_id=? AND published_at=?",(e.world,s['id'],e.tick)).fetchone()==(1,)
        events.register('MO','Signal','1','Publish',source,command_version='1')
        reactions={('government','stable',D):lambda f:[Plan('review','PA','Review','1',{'id':f.fact+'-review'},0,'PUBLICATION_OBSERVATION')],
                   ('economy','normal','pressure'):lambda f:[Plan('market','MM','Assess','1',{'id':f.fact+'-market'},0,'PUBLICATION_OBSERVATION')]}
        def publish(db,e,k):
            db.execute("INSERT INTO publication VALUES(?,?,?,'PUBLIC')",(e.world,e.payload['id'],e.tick))
            if e.payload['id']=='reject': raise Rejected('TEST_REJECT')
            event=events.emit(db,k,e,'f-'+e.payload['id'],'Signal','1',e.payload)
            state,first=route(db,k,event,events,c,'1','chart',reactions)
            state2,second=route(db,k,event,events,c,'1','chart',reactions)
            assert state==state2 and first==second
        def owner(db,e,k):
            db.execute("INSERT INTO publication VALUES(?,?,?,'RESTRICTED')",(e.world,e.payload['id'],e.tick))
        commands.register('MO','Publish','1',valid,publish)
        commands.register('PA','Review','1',lambda p:set(p)=={'id'},owner)
        commands.register('MM','Assess','1',lambda p:set(p)=={'id'},owner)
        k=Kernel(commands)
        def put(id,severity,world='w',situation='case'):
            with tx(db): k.enqueue(db,Envelope(world,id,'cmd-'+id,'MO','Publish','1',20,'OWNER_EXECUTION',0,None,dict(id=id,severity=severity,situation=situation,chart_version='1')))
        put('shock',90); put('vote',60); put('isolated',90,situation='other'); put('reject',90); put('shock',90,world='other')
        k.advance(db,'w',20,'OWNER_EXECUTION')
        def count(f): return db.execute("SELECT count(*) FROM scheduled_event WHERE world_id='w' AND causation_fact_id=?",(f,)).fetchone()[0]
        try: k.dispatch(db,'w','shock',True)
        except RuntimeError: pass
        else: raise AssertionError('fault not injected')
        assert count('f-shock')==0
        assert k.dispatch(db,'w','shock')=='APPLIED' and count('f-shock')==2
        assert k.dispatch(db,'w','shock')=='REPLAY' and count('f-shock')==2
        assert k.dispatch(db,'w','vote')=='APPLIED' and count('f-vote')==0
        assert k.dispatch(db,'w','isolated')=='APPLIED' and count('f-isolated')==2
        assert k.dispatch(db,'w','reject')=='REJECTED' and count('f-reject')==0
        assert db.execute("SELECT count(*) FROM domain_fact WHERE world_id='other'").fetchone()==(0,)
        k.advance(db,'other',20,'OWNER_EXECUTION')
        assert k.dispatch(db,'other','shock')=='APPLIED'
        assert db.execute("SELECT count(*) FROM scheduled_event WHERE world_id='other' AND causation_fact_id='f-shock'").fetchone()==(2,)
        k.advance(db,'w',20,'PUBLICATION_OBSERVATION')
        while k.pending(db,'w'): assert k.dispatch(db,'w',k.pending(db,'w')[0][0])=='APPLIED'
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        print('SITUATION_CAUSAL_REFERENCE_OK')
    finally: db.close()
if __name__=='__main__': main()
