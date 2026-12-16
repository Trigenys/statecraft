"""Independent Python oracle over the real sealed kernel, plus process reopen and hash comparison."""
import argparse,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'db/schema'))
from sealed_command_reference import StrictRegistry,SealedKernel,DDL
from runtime_reference import Envelope,Rejected,tx,canonical,fingerprint
from qualify_roots import fixture
from qualify_simulation import lift

def reference():
    db=fixture();lift(db,'scheduled_event');db.executescript(DDL)
    with tx(db):
        db.execute("UPDATE world_session SET logical_time=0,phase='OWNER_EXECUTION'")
        db.execute("CREATE TABLE counter(world TEXT PRIMARY KEY,value INTEGER NOT NULL)")
        db.executemany("INSERT INTO counter VALUES(?,0)",[('w',),('other',)])
    reg=StrictRegistry()
    def handler(db,e,k):
        old=db.execute("SELECT value FROM counter WHERE world=?",(e.world,)).fetchone()[0]
        new=old+e.payload['delta']
        if new<0:raise Rejected('INSUFFICIENT')
        db.execute("UPDATE counter SET value=? WHERE world=?",(new,e.world))
    reg.register('MM','AdjustCounter','1',lambda p:set(p)=={'delta'} and type(p['delta']) is int and -1000<=p['delta']<=1000,handler)
    k=SealedKernel(reg)
    with tx(db):
        for world,id,tick,p,d in [('w','later',2,0,9),('w','second',1,0,3),('w','first',1,-1,7),('w','denied',1,1,-20),('other','first',1,0,5)]:
            k.enqueue(db,Envelope(world,id,id,'MM','AdjustCounter','1',tick,'OWNER_EXECUTION',p,None,{'delta':d}))
    def snap(world):
        tick=db.execute("SELECT logical_time FROM world_session WHERE world_id=?",(world,)).fetchone()[0]
        value=db.execute("SELECT value FROM counter WHERE world=?",(world,)).fetchone()[0]
        queue=[]
        for id,seq,status,seal in db.execute("""SELECT e.schedule_id,e.sequence,e.status,s.digest FROM scheduled_event e JOIN r03_command_seal s
          ON s.world_id=e.world_id AND s.schedule_id=e.schedule_id WHERE e.world_id=? ORDER BY due_time,priority,sequence,e.schedule_id""",(world,)):
            queue.append(dict(id=id,seq=seq,status=status,fp=fingerprint(k.read(db,world,id)[0].body()),seal=seal))
        return canonical(dict(world=world,tick=tick,value=value,queue=queue))
    k.advance(db,'w',1,'OWNER_EXECUTION');initial=snap('w')
    for id in ('first','second','denied'):k.dispatch(db,'w',id)
    k.advance(db,'w',2,'OWNER_EXECUTION');k.dispatch(db,'w','later')
    k.advance(db,'other',1,'OWNER_EXECUTION');k.dispatch(db,'other','first')
    final=[snap('w'),snap('other')];db.close();return initial,final

def main():
    p=argparse.ArgumentParser();p.add_argument('--binary',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    initial,final=reference()
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'world.sqlite'
        def run(mode):
            out=subprocess.run([str(args.binary.resolve()),str(path),mode],capture_output=True,encoding='utf-8',check=True)
            return out.stdout.splitlines(),out.stderr.strip()
        prepared,_=run('prepare');resumed,_=run('resume');verified,version=run('verify')
        assert prepared==[initial],(prepared,initial)
        assert resumed==verified==final,(resumed,verified,final)
        report={'status':'NATIVE_STORAGE_SUBSET_ONLY','sqlite':version,'worlds':2,'commands':5,'final_values':[19,5],
          'sha256_of_matching_snapshots':hashlib.sha256(('\n'.join([initial,*final])+'\n').encode()).hexdigest(),
          'limits':'Clean process reopen after injected transaction rollback; no kill/power-loss, backup, migration upgrade, full D04 schema, Godot or Android.'}
        args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
