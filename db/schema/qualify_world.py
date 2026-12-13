"""D05 batch 03: bounded world-system owner transactions on candidate DDL."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile

from qualify import scripts
from qualify_roots import ROOT, Checks, require, tx, canonical, receipt, fixture as root_fixture
from qualify_transactions import fixture
from qualify_simulation import lift, pack


def asset_fixture():
    db=fixture()
    pack(db)
    lift(db,'public_asset')
    with tx(db):
        db.execute("INSERT INTO bill VALUES('w','b','1','ADOPTED',1)")
        db.execute("INSERT INTO enacted_act VALUES('w','act','1',2,3,'EFFECTIVE','b','1')")
        db.execute("INSERT INTO public_service VALUES('w','water','LOCAL_WATER_SERVICE','litre_per_tick')")
        db.execute("INSERT INTO public_asset VALUES('w','pump','SERVICE_EQUIPMENT','TEST_READY','p','1','t','c')")
        db.execute("INSERT INTO infrastructure_project VALUES('w','p1','EXECUTING','act','1')")
        db.execute("INSERT INTO delivery_milestone VALUES('w','m1','PENDING',NULL,'p1')")
        db.execute("INSERT INTO link_ma_121_infrastructure_project_public_asset VALUES('w','p1','pump')")
    return db


def capacity(db,tick):
    rows=db.execute("""SELECT capacity,unit FROM asset_capacity_contribution
        WHERE world_id='w' AND public_service_182_service_id='water'
        AND valid_interval_from<=? AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(tick,tick)).fetchall()
    require(all(unit=='litre_per_tick' for _,unit in rows),'inconsistent capacity unit')
    return sum(int(value) for value,_ in rows)


def commission(db,amount,unit,tick=20,fault=False):
    require(type(amount) is int and 0<amount<=1000 and unit=='litre_per_tick' and tick==20,'invalid capacity')
    with tx(db):
        require(db.execute("""SELECT 1 FROM infrastructure_project p JOIN enacted_act a
          ON a.world_id=p.world_id AND a.act_id=p.act_act_id AND a.version=p.act_version
          JOIN delivery_milestone m ON m.world_id=p.world_id AND m.infrastructure_project_120_project_id=p.project_id
          JOIN link_ma_121_infrastructure_project_public_asset l ON l.world_id=p.world_id AND l.left_project_id=p.project_id
          WHERE p.world_id='w' AND p.project_id='p1' AND p.status='EXECUTING'
          AND a.status='EFFECTIVE' AND a.effective_at<=? AND m.milestone_id='m1'
          AND m.status='VERIFIED' AND m.verified_at<=? AND l.right_asset_id='pump'""",(tick,tick)).fetchone(),'project not verified')
        require(not db.execute("""SELECT 1 FROM asset_capacity_contribution
          WHERE world_id='w' AND public_service_182_service_id='water' AND public_asset_183_asset_id='pump'
          AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(tick,)).fetchone(),'duplicate capacity')
        db.execute("INSERT INTO asset_capacity_contribution VALUES('w','c1',?,?,?,NULL,'water','pump')",(str(amount),unit,tick))
        if fault: raise RuntimeError('injected')
        db.execute("UPDATE infrastructure_project SET status='RECEIVED' WHERE world_id='w' AND project_id='p1'")


def infrastructure():
    db=asset_fixture(); c=Checks()
    try:
        c.ok('unreceived asset has no capacity',capacity(db,20)==0)
        c.reject('pending milestone cannot commission',lambda:commission(db,100,'litre_per_tick'))
        with tx(db): db.execute("UPDATE delivery_milestone SET status='VERIFIED',verified_at=21 WHERE world_id='w' AND milestone_id='m1'")
        c.reject('future verification',lambda:commission(db,100,'litre_per_tick'))
        with tx(db): db.execute("UPDATE delivery_milestone SET verified_at=19 WHERE world_id='w' AND milestone_id='m1'")
        c.reject('wrong physical unit',lambda:commission(db,100,'piece'))
        c.reject('negative capacity',lambda:commission(db,-1,'litre_per_tick'))
        c.reject('interrupted receipt',lambda:commission(db,100,'litre_per_tick',fault=True),(RuntimeError,))
        c.ok('rollback preserves project and capacity',capacity(db,20)==0 and db.execute("SELECT status FROM infrastructure_project").fetchone()==('EXECUTING',))
        commission(db,100,'litre_per_tick')
        c.ok('capacity at effective boundary',capacity(db,19)==0 and capacity(db,20)==100)
        c.ok('receipt and capacity committed',db.execute("SELECT status FROM infrastructure_project").fetchone()==('RECEIVED',))
        c.reject('duplicate commission',lambda:commission(db,100,'litre_per_tick'))
        c.ok('capacity not double counted',capacity(db,20)==100)
        return c.items
    finally: db.close()


def disruption(db,iid,loss,tick,unit='litre_per_tick',fault=False):
    require(type(loss) is int and loss>0 and tick==20 and unit=='litre_per_tick','invalid loss')
    with tx(db):
        row=db.execute("""SELECT contribution_id,capacity,valid_interval_from FROM asset_capacity_contribution
          WHERE world_id='w' AND public_asset_183_asset_id='pump' AND public_service_182_service_id='water'
          AND unit=? AND valid_interval_to IS NULL""",(unit,)).fetchone()
        require(row and row[2]<tick and loss<=int(row[1]),'loss exceeds active capacity or invalid interval')
        db.execute("INSERT INTO incident VALUES('w',?,'SERVICE_DISRUPTION','TEST',?,NULL,NULL)",(iid,tick))
        db.execute("INSERT INTO asset_incident_impact VALUES('w',?,?,?,?,'test-impact-v1','pump',?)",('impact-'+iid,str(-loss),unit,tick,iid))
        db.execute("UPDATE asset_capacity_contribution SET valid_interval_to=? WHERE world_id='w' AND contribution_id=?",(tick,row[0]))
        if fault: raise RuntimeError('injected')
        db.execute("INSERT INTO asset_capacity_contribution VALUES('w',?,?,?,?,NULL,'water','pump')",('after-'+iid,str(int(row[1])-loss),unit,tick))
        db.execute("INSERT INTO crisis_state VALUES('w',?,'OPEN',?)",('crisis-'+iid,canonical({'from':tick})))
        db.execute("INSERT INTO link_ma_138_incident_crisis_state VALUES('w',?,?)",(iid,'crisis-'+iid))


def crises():
    db=asset_fixture(); c=Checks()
    try:
        lift(db,'incident')
        with tx(db):
            db.execute("INSERT INTO asset_capacity_contribution VALUES('w','initial','100','litre_per_tick',0,NULL,'water','pump')")
        c.reject('loss exceeds capacity',lambda:disruption(db,'bad',101,20))
        c.reject('wrong unit',lambda:disruption(db,'bad',10,20,'piece'))
        c.reject('future incident',lambda:disruption(db,'bad',10,21))
        c.reject('interruption rolls back',lambda:disruption(db,'fault',30,20,fault=True),(RuntimeError,))
        c.ok('no incident or impact from failure',db.execute('SELECT count(*) FROM incident').fetchone()==(0,) and db.execute('SELECT count(*) FROM asset_incident_impact').fetchone()==(0,))
        c.ok('capacity restored after failure',capacity(db,20)==100)
        disruption(db,'event',30,20)
        c.ok('historical capacity preserved',capacity(db,19)==100)
        c.ok('capacity reduced exactly',capacity(db,20)==70)
        c.ok('incident linked to crisis',db.execute("SELECT left_incident_id,right_crisis_id FROM link_ma_138_incident_crisis_state").fetchall()==[('event','crisis-event')])
        c.ok('impact recorded once',db.execute("SELECT delta,unit FROM asset_incident_impact").fetchall()==[('-30','litre_per_tick')])
        c.reject('repeat incident rejected',lambda:disruption(db,'event',30,20))
        c.ok('repeat did not reduce capacity',capacity(db,20)==70)
        return c.items
    finally: db.close()


def remedy(db,world,rid,jid,version,tick,fault=False):
    require(tick==20,'unsupported execution instant')
    with tx(db):
        row=db.execute("""SELECT j.status,j.effective_at,c.status FROM judgment j JOIN case_file c
          ON c.world_id=j.world_id AND c.review_id=j.case_file_083_review_id
          WHERE j.world_id=? AND j.judgment_id=? AND j.version=?""",(world,jid,version)).fetchone()
        require(row and row[0]=='TEST_ENFORCEABLE' and row[1] is not None and row[1]<=tick and row[2]=='TEST_DECIDED','judgment not executable')
        # Fixture supports one recorded remedy per exact judgment version, not real enforcement.
        require(not db.execute("SELECT 1 FROM remedy WHERE world_id=? AND judgment_084_judgment_id=? AND judgment_084_version=?",(world,jid,version)).fetchone(),'remedy already recorded')
        db.execute("INSERT INTO remedy VALUES(?,?,'TEST_CORRECTION','TEST_RECORDED',?,?,?)",(world,rid,tick,jid,version))
        if fault: raise RuntimeError('injected')


def justice():
    db=fixture(); c=Checks()
    try:
        lift(db,'case_file','judgment','remedy')
        with tx(db):
            db.executemany("INSERT INTO case_file VALUES(?,?,'TEST_REVIEW','TEST_DECIDED',1)",[('w','case'),('other','case')])
            db.executemany("INSERT INTO judgment VALUES('w',?, '1',?,?,'case')",[('ok',10,'TEST_ENFORCEABLE'),('pending',10,'TEST_PENDING'),('future',21,'TEST_ENFORCEABLE'),('no-date',None,'TEST_ENFORCEABLE')])
        c.reject('pending judgment',lambda:remedy(db,'w','bad','pending','1',20))
        c.reject('future effective judgment',lambda:remedy(db,'w','bad','future','1',20))
        c.reject('missing effective date',lambda:remedy(db,'w','bad','no-date','1',20))
        c.reject('unknown version',lambda:remedy(db,'w','bad','ok','2',20))
        c.reject('other world judgment',lambda:remedy(db,'other','bad','ok','1',20))
        c.reject('interrupted remedy record',lambda:remedy(db,'w','fault','ok','1',20,True),(RuntimeError,))
        c.ok('failed execution no record',db.execute('SELECT count(*) FROM remedy').fetchone()==(0,))
        remedy(db,'w','r','ok','1',20)
        c.reject('duplicate remedy',lambda:remedy(db,'w','r2','ok','1',20))
        c.ok('exact judgment reference retained',db.execute("SELECT judgment_084_judgment_id,judgment_084_version FROM remedy").fetchall()==[('ok','1')])
        c.ok('judgment unchanged',db.execute("SELECT status,effective_at FROM judgment WHERE judgment_id='ok'").fetchone()==('TEST_ENFORCEABLE',10))
        return c.items
    finally: db.close()


def ratify(db,country,rid,version,tick):
    require(type(tick) is int and 0<=tick<=20,'invalid decision time')
    with tx(db):
        require(db.execute("""SELECT 1 FROM treaty_party p JOIN treaty t ON t.world_id=p.world_id AND t.treaty_id=p.treaty_id AND t.version=p.version
          WHERE p.world_id='w' AND p.treaty_id='t' AND p.version=? AND p.country_instance_id=?
          AND p.status='TEST_SIGNATORY' AND p.valid_interval_from<=? AND (p.valid_interval_to IS NULL OR p.valid_interval_to>?)
          AND t.status='TEST_SIGNED'""",(version,country,tick,tick)).fetchone(),'not eligible signatory')
        require(not db.execute("""SELECT 1 FROM ratification WHERE world_id='w' AND treaty_132_treaty_id='t'
          AND treaty_132_version=? AND world_country_133_country_instance_id=?""",(version,country)).fetchone(),'duplicate ratification')
        db.execute("INSERT INTO ratification VALUES('w',?,'TEST_APPROVED',?,'t',?,?)",(rid,tick,version,country))


def activate_treaty(db,version,tick,fault=False):
    require(tick==20,'unsupported activation instant')
    with tx(db):
        require(db.execute("SELECT 1 FROM treaty WHERE world_id='w' AND treaty_id='t' AND version=? AND status='TEST_SIGNED' AND effective_at IS NULL",(version,)).fetchone(),'not signed treaty')
        parties={x[0] for x in db.execute("""SELECT country_instance_id FROM treaty_party WHERE world_id='w' AND treaty_id='t' AND version=?
          AND status='TEST_SIGNATORY' AND valid_interval_from<=? AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(version,tick,tick))}
        approved={x[0] for x in db.execute("""SELECT world_country_133_country_instance_id FROM ratification WHERE world_id='w'
          AND treaty_132_treaty_id='t' AND treaty_132_version=? AND status='TEST_APPROVED' AND decided_at<=?""",(version,tick))}
        require(len(parties)==2 and parties==approved,'fixture requires both signatories')
        db.execute("UPDATE treaty SET status='TEST_EFFECTIVE',effective_at=? WHERE world_id='w' AND treaty_id='t' AND version=?",(tick,version))
        if fault: raise RuntimeError('injected')


def diplomacy():
    db=fixture(); c=Checks()
    try:
        pack(db); lift(db,'treaty','treaty_party','ratification')
        with tx(db):
            db.execute("INSERT INTO world_country VALUES('w','c2','2020-01-01','ACTIVE','p','1')")
            db.execute("INSERT INTO world_country VALUES('w','outsider','2020-01-01','ACTIVE','p','1')")
            db.executemany("INSERT INTO treaty VALUES('w','t',?,'TEST_SIGNED',NULL)",[('1',),('2',)])
            for ver in ('1','2'):
                for cid in ('c','c2'):
                    db.execute("INSERT INTO treaty_party VALUES('w','t',?,?,'TEST_SIGNATORY',0,NULL)",(ver,cid))
        c.reject('unsigned party cannot ratify',lambda:ratify(db,'outsider','bad','1',10))
        c.reject('wrong treaty version',lambda:ratify(db,'c','bad','3',10))
        c.reject('future ratification',lambda:ratify(db,'c','bad','1',21))
        ratify(db,'c','r1','1',10)
        c.reject('one ratification insufficient',lambda:activate_treaty(db,'1',20))
        c.reject('duplicate country ratification',lambda:ratify(db,'c','bad','1',11))
        ratify(db,'c2','r2','2',10)
        c.reject('other edition cannot satisfy ratification',lambda:activate_treaty(db,'1',20))
        ratify(db,'c2','r3','1',12)
        c.reject('interrupted activation',lambda:activate_treaty(db,'1',20,True),(RuntimeError,))
        c.ok('rollback preserves signed state',db.execute("SELECT status,effective_at FROM treaty WHERE version='1'").fetchone()==('TEST_SIGNED',None))
        activate_treaty(db,'1',20)
        c.ok('both ratified version activates',db.execute("SELECT status,effective_at FROM treaty WHERE version='1'").fetchone()==('TEST_EFFECTIVE',20))
        c.ok('other edition unchanged',db.execute("SELECT status,effective_at FROM treaty WHERE version='2'").fetchone()==('TEST_SIGNED',None))
        c.reject('already effective cannot reactivate',lambda:activate_treaty(db,'1',20))
        return c.items
    finally: db.close()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(db,world):
    row=db.execute("SELECT world_id,logical_time,phase,seed,engine_version FROM world_session WHERE world_id=?",(world,)).fetchone()
    require(row,'unknown world')
    actors=db.execute("SELECT character_id,origin,life_status FROM character WHERE world_id=? ORDER BY character_id",(world,)).fetchall()
    # Bounded deterministic payload: WT and named CA rows only.
    return canonical({'world':list(row),'characters':[list(x) for x in actors]}).encode('ascii')


def put_blob(folder,data):
    name=sha(data); path=folder/name
    if path.exists():
        require(path.read_bytes()==data,'existing content hash mismatch')
        return name
    fd,tmp=tempfile.mkstemp(dir=folder)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return name


def capture(db,folder,world,sid,fault=False):
    with tx(db):
        data=snapshot(db,world)
        watermark=db.execute("SELECT coalesce(max(commit_sequence),0) FROM domain_fact WHERE world_id=?",(world,)).fetchone()[0]
        require(watermark>0,'no committed fact watermark')
        engine=db.execute("SELECT engine_version FROM world_session WHERE world_id=?",(world,)).fetchone()[0]
        content=put_blob(folder,data)
        db.execute("INSERT INTO save_envelope VALUES(?,?,?,?,'CAPTURED')",(world,sid,content,watermark))
        db.execute("INSERT INTO snapshot_component VALUES(?,?,'world-actors','WT','fixture-1',?)",(world,sid,content))
        db.execute("INSERT INTO save_version_binding VALUES(?,?,'engine','ENGINE',?,?,'engine')",(world,sid,engine,sha(engine.encode())))
        db.execute("INSERT INTO save_version_binding VALUES(?,?,'format','FORMAT','fixture-1',?,'format')",(world,sid,sha(b'fixture-1')))
        if fault: raise RuntimeError('injected')
    return content


def verify(db,folder,world,sid,engine):
    row=db.execute("SELECT integrity,watermark,status FROM save_envelope WHERE world_id=? AND save_id=?",(world,sid)).fetchone()
    require(row and row[2] in ('CAPTURED','VALIDATED','PUBLISHED'),'not captured')
    require(len(row[0])==64 and all(x in '0123456789abcdef' for x in row[0]),'invalid digest')
    path=folder/row[0]
    require(path.is_file(),'missing blob')
    data=path.read_bytes()
    require(sha(data)==row[0],'corrupt blob')
    require(db.execute("SELECT integrity FROM snapshot_component WHERE world_id=? AND save_id=? AND component_id='world-actors' AND realm='WT' AND version='fixture-1'",(world,sid)).fetchone()==(row[0],),'component mismatch')
    bindings=db.execute("SELECT kind,dependency_id,version,content_hash FROM save_version_binding WHERE world_id=? AND save_id=?",(world,sid)).fetchall()
    require(set(bindings)=={('ENGINE','engine',engine,sha(engine.encode())),('FORMAT','format','fixture-1',sha(b'fixture-1'))},'incompatible dependency')
    payload=json.loads(data)
    require(payload['world'][0]==world and payload['world'][4]==engine,'world or engine mismatch')
    return payload


def publish(db,folder,world,sid,engine,fault=False):
    with tx(db):
        require(db.execute("SELECT status FROM save_envelope WHERE world_id=? AND save_id=?",(world,sid)).fetchone()==('CAPTURED',),'not publishable')
        verify(db,folder,world,sid,engine)
        db.execute("UPDATE save_envelope SET status='VALIDATED' WHERE world_id=? AND save_id=?",(world,sid))
        if fault: raise RuntimeError('injected')
        db.execute("UPDATE save_envelope SET status='PUBLISHED' WHERE world_id=? AND save_id=?",(world,sid))


def saves():
    db=root_fixture(); c=Checks()
    try:
        with tx(db):
            db.execute("INSERT INTO character VALUES('w','a','CITIZEN','ALIVE')")
            db.execute("INSERT INTO character VALUES('other','secret','CITIZEN','ALIVE')")
            # Synthetic committed watermark; source contract remains outside this lane.
            db.execute("INSERT INTO domain_fact VALUES('w','f','WT','fixture',1,1,NULL,NULL,1)")
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            h=capture(db,folder,'w','old')
            c.ok('file digest equals manifest',sha((folder/h).read_bytes())==h)
            c.reject('wrong engine',lambda:publish(db,folder,'w','old','wrong'))
            publish(db,folder,'w','old','fixture-1')
            c.ok('published payload scoped',verify(db,folder,'w','old','fixture-1')['characters']==[['a','CITIZEN','ALIVE']])
            c.reject('other world cannot load',lambda:verify(db,folder,'other','old','fixture-1'))
            with tx(db): db.execute("UPDATE world_session SET logical_time=21 WHERE world_id='w'")
            c.reject('capture interruption',lambda:capture(db,folder,'w','failed',True),(RuntimeError,))
            c.ok('failed capture no metadata',db.execute("SELECT count(*) FROM save_envelope WHERE save_id='failed'").fetchone()==(0,))
            h2=capture(db,folder,'w','new')
            c.ok('new state yields different digest',h2!=h)
            c.reject('publication interruption',lambda:publish(db,folder,'w','new','fixture-1',True),(RuntimeError,))
            c.ok('new capture not falsely published',db.execute("SELECT status FROM save_envelope WHERE save_id='new'").fetchone()==('CAPTURED',))
            c.ok('old published snapshot unchanged',verify(db,folder,'w','old','fixture-1')['world'][1]==20)
            data=(folder/h2).read_bytes()
            (folder/h2).write_bytes(b'corrupt')
            c.reject('tampered blob rejected',lambda:publish(db,folder,'w','new','fixture-1'))
            (folder/h2).write_bytes(data)
            publish(db,folder,'w','new','fixture-1')
            c.ok('new snapshot readable',verify(db,folder,'w','new','fixture-1')['world'][1]==21)
            c.ok('both save editions preserved',db.execute("SELECT count(*) FROM save_envelope WHERE status='PUBLISHED'").fetchone()==(2,))
            c.reject('published save cannot republish',lambda:publish(db,folder,'w','new','fixture-1'))
        return c.items
    finally: db.close()


if __name__=='__main__':
    lanes={'infrastructure':infrastructure,'crises':crises,'justice':justice,'diplomacy':diplomacy,'saves':saves}
    p=argparse.ArgumentParser()
    p.add_argument('--lot',choices=(*lanes,'all'),default='all')
    arg=p.parse_args()
    selected=list(lanes) if arg.lot=='all' else [arg.lot]
    with ThreadPoolExecutor(max_workers=len(selected)) as pool:
        results=dict(zip(selected,pool.map(lambda name:lanes[name](),selected)))
    print(json.dumps({'sqlite':sqlite3.sqlite_version,'schema_sha256':[sha(s.encode()) for s in scripts(ROOT)],
      'lots':{k:{'checks':len(v),'results':v} for k,v in results.items()},'total':sum(map(len,results.values())),
      'status':'BOUNDED_FIXTURE_ONLY','limits':'Synthetic policy only; partial save payload, no full restore, power-loss durability, real legal authority, asset engineering or production activation.'},indent=2))
