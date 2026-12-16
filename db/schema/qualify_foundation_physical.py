"""Bounded foundation C: measured infrastructure condition and disruption severity."""
import json
from qualify_roots import Checks
from qualify_world import asset_fixture,capacity
from qualify_simulation import lift
from runtime_reference import Registry,Kernel,Envelope,tx,require,canonical
from causal_reference import EventRegistry

UNIT='litre_per_tick'
RATED=100
def condition(tick,observed):
    require(type(tick) is int and tick>=0 and type(observed) is int and 0<=observed<=RATED,'invalid measurement')
    return {'version':'pump-throughput-v1','inspection_tick':tick,'rated':RATED,'measured':observed,'unit':UNIT}
def severity(before,after):
    require(type(before) is int and type(after) is int and 0<before<=RATED and 0<=after<before,'invalid loss')
    return {'version':'service-loss-v1','loss':before-after,'baseline':before,'unit':UNIT,'loss_bps':(before-after)*10000//before}
def main():
    c=Checks();db=asset_fixture()
    try:
        lift(db,'incident','scheduled_event','domain_fact')
        with tx(db):
            db.execute("UPDATE world_session SET phase='DUE_AUTHORITY' WHERE world_id='w'")
            db.execute("UPDATE public_asset SET condition=? WHERE world_id='w' AND asset_id='pump'",(canonical(condition(19,100)),))
            db.execute("INSERT INTO asset_capacity_contribution VALUES('w','initial','100','litre_per_tick',0,NULL,'water','pump')")
        events=EventRegistry(); reg=Registry()
        def valid(p):return set(p)=={'asset','observed','unit'} and p['asset']=='pump' and p['unit']==UNIT and type(p['observed']) is int and 0<=p['observed']<=RATED
        def verify(db,e,s):
            row=db.execute("SELECT severity FROM incident WHERE world_id=? AND incident_id=?",(e.world,e.command)).fetchone()
            asset=db.execute("SELECT condition FROM public_asset WHERE world_id=? AND asset_id='pump'",(e.world,)).fetchone()
            return bool(row and asset and s=={'incident':e.command,'severity':json.loads(row[0]),'condition':json.loads(asset[0])})
        events.register('EC','MeasuredServiceDisruption','1','InspectDisruption',verify,command_version='1')
        def handler(db,e,k):
            require(e.world=='w','fixture world')
            row=db.execute("""SELECT a.condition,c.contribution_id,c.capacity,c.valid_interval_from
              FROM public_asset a JOIN asset_capacity_contribution c ON c.world_id=a.world_id AND c.public_asset_183_asset_id=a.asset_id
              WHERE a.world_id='w' AND a.asset_id='pump' AND a.kind='SERVICE_EQUIPMENT' AND c.unit=? AND c.valid_interval_to IS NULL""",(UNIT,)).fetchall()
            require(len(row)==1,'ambiguous capacity')
            old,id,before,start=row[0];before=int(before)
            old=json.loads(old)
            require(old==condition(old['inspection_tick'],before) and start<e.tick and old['inspection_tick']<e.tick,'stale/inconsistent inspection')
            after=e.payload['observed']; measured=condition(e.tick,after); impact=severity(before,after)
            db.execute("INSERT INTO incident VALUES('w',?,'SERVICE_DISRUPTION',?,?,NULL,NULL)",(e.command,canonical(impact),e.tick))
            db.execute("INSERT INTO asset_incident_impact VALUES('w',?,?,?,?,'pump-throughput-v1','pump',?)",('impact-'+e.command,str(after-before),UNIT,e.tick,e.command))
            db.execute("UPDATE asset_capacity_contribution SET valid_interval_to=? WHERE world_id='w' AND contribution_id=?",(e.tick,id))
            db.execute("INSERT INTO asset_capacity_contribution VALUES('w',?,?,?,?,NULL,'water','pump')",('after-'+e.command,str(after),UNIT,e.tick))
            db.execute("UPDATE public_asset SET condition=? WHERE world_id='w' AND asset_id='pump'",(canonical(measured),))
            events.emit(db,k,e,'fact-'+e.command,'MeasuredServiceDisruption','1',dict(incident=e.command,severity=impact,condition=measured))
        reg.register('EC','InspectDisruption','1',valid,handler);k=Kernel(reg)
        def put(id,observed,unit=UNIT):
            with tx(db):k.enqueue(db,Envelope('w',id,id,'EC','InspectDisruption','1',20,'OWNER_EXECUTION',0,None,dict(asset='pump',observed=observed,unit=unit)))
        c.reject('wrong physical unit',lambda:put('wrong',70,'piece'))
        c.reject('out of range reading',lambda:put('bad',101))
        c.reject('boolean reading',lambda:put('bad',True))
        c.reject('zero denominator',lambda:severity(0,0))
        c.ok('relative loss distinguished from design capacity',severity(70,35)['loss_bps']==5000)
        put('inspect',70);k.advance(db,'w',20,'OWNER_EXECUTION')
        c.reject('interruption rolls back condition, impact and fact',lambda:k.dispatch(db,'w','inspect',True),(RuntimeError,))
        c.ok('original capacity preserved',capacity(db,20)==100 and not db.execute("SELECT 1 FROM incident").fetchone() and not db.execute("SELECT 1 FROM domain_fact").fetchone())
        c.ok('measured incident applied',k.dispatch(db,'w','inspect')=='APPLIED')
        c.ok('historical capacity preserved',capacity(db,19)==100 and capacity(db,20)==70)
        c.ok('condition typed measurement',json.loads(db.execute("SELECT condition FROM public_asset").fetchone()[0])==condition(20,70))
        c.ok('severity computed from observed loss',json.loads(db.execute("SELECT severity FROM incident").fetchone()[0])==severity(100,70))
        c.ok('physical impact exact',db.execute("SELECT delta,unit FROM asset_incident_impact").fetchone()==('-30',UNIT))
        c.ok('replay cannot reduce again',k.dispatch(db,'w','inspect')=='REPLAY' and capacity(db,20)==70)
        c.ok('FK integrity',not db.execute('PRAGMA foreign_key_check').fetchall())
        return c.items
    finally:db.close()
