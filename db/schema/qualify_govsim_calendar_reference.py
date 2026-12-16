import json
import sys
from copy import deepcopy
from qualify_roots import fixture
from qualify_simulation import lift
from runtime_reference import Registry,Kernel,tx
from govsim_calendar_reference import install_calendar

def main():
    data=json.load(open(sys.argv[1],encoding='utf-8'))
    pack,result=data['pack'],data['result']
    db=fixture()
    try:
        lift(db,'scheduled_event')
        with tx(db): db.execute("UPDATE world_session SET phase='DUE_AUTHORITY'")
        registry=Registry()
        def valid(p):
            return set(p)=={'id','archetype','deadline'} and type(p['deadline']) is int
        def handler(db,e,k):
            db.execute("INSERT INTO publication VALUES(?,?,?,'PUBLIC')",(e.world,e.payload['id'],e.tick))
        registry.register('MO','PublishCrisis','1',valid,handler)
        k=Kernel(registry)
        def apply(r,world='w'):
            with tx(db): return install_calendar(db,k,world,20,pack,r)
        bad=deepcopy(result);bad['entries'][-1]['deadline']+=1
        try: apply(bad)
        except ValueError: pass
        else: raise AssertionError('forged deadline')
        assert not k.pending(db,'w')
        out=apply(result)
        assert apply(result)==out and len(k.pending(db,'w'))==len(out)
        other=apply(result,'other')
        assert {e.schedule for e in out}.isdisjoint(e.schedule for e in other)
        for e in out:
            k.advance(db,'w',e.tick,e.phase)
            assert k.dispatch(db,'w',e.schedule)=='APPLIED'
            assert k.dispatch(db,'w',e.schedule)=='REPLAY'
        assert apply(result)==out and not k.pending(db,'w')
        assert len(k.pending(db,'other'))==len(other)
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        print('STATECRAFT_GOVSIM_OWNER_CALENDAR_OK')
    finally: db.close()
if __name__=='__main__':main()
