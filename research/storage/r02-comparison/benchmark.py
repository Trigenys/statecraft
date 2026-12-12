import json, os, sqlite3, tempfile, time, sys, resource, subprocess, statistics, hashlib, fcntl
from pathlib import Path

def atomic(p,s):
    q=p.with_suffix('.tmp')
    with open(q,'w') as f:
        json.dump(s,f,separators=(',',':'),sort_keys=True); f.flush(); os.fsync(f.fileno())
    os.replace(q,p)
    fd=os.open(p.parent,os.O_RDONLY); os.fsync(fd); os.close(fd)

def conn(p):
    d=sqlite3.connect(p,isolation_level=None,timeout=.15)
    d.execute('PRAGMA journal_mode=WAL'); d.execute('PRAGMA synchronous=FULL'); d.execute('PRAGMA foreign_keys=ON')
    return d

def init(p,k,n):
    rows=[(str(i),i%20,i%100) for i in range(n)]
    if k=='file': atomic(p,{'version':1,'rows':{i:[g,v] for i,g,v in rows}})
    else:
        d=conn(p); d.executescript('CREATE TABLE state(id TEXT PRIMARY KEY, grp INTEGER NOT NULL, val INTEGER NOT NULL) STRICT; CREATE INDEX by_group ON state(grp); PRAGMA user_version=1;')
        d.execute('BEGIN'); d.executemany('INSERT INTO state VALUES(?,?,?)',rows); d.commit(); d.close()

def load(p,k):
    if k=='file': return json.loads(p.read_text())
    d=conn(p); s={'version':d.execute('PRAGMA user_version').fetchone()[0],'rows':{i:[g,v] for i,g,v in d.execute('SELECT * FROM state')}}; d.close(); return s

def mutate(p,k,updates,crash=None):
    if k=='file':
        with open(str(p)+'.lock','a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX); s=load(p,k)
            for i,v in updates: s['rows'][i][1]+=v
            if crash=='before':
                q=p.with_suffix('.tmp'); q.write_text(json.dumps(s)); os._exit(73)
            atomic(p,s)
            if crash=='after': os._exit(74)
    else:
        d=conn(p); d.execute('BEGIN IMMEDIATE'); d.executemany('UPDATE state SET val=val+? WHERE id=?',[(v,i) for i,v in updates])
        if crash=='before': os._exit(73)
        d.commit()
        if crash=='after': os._exit(74)
        d.close()

def migrate(p,k,crash=False):
    if k=='file':
        with open(str(p)+'.lock','a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX); s=load(p,k); s['version']=2
            if crash: p.with_suffix('.tmp').write_text(json.dumps(s)); os._exit(73)
            atomic(p,s)
    else:
        d=conn(p); d.execute('BEGIN IMMEDIATE'); d.execute('CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL) STRICT'); d.execute('PRAGMA user_version=2')
        if crash: os._exit(73)
        d.commit(); d.close()

def digest(s): return hashlib.sha256(json.dumps(s,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def ms(t): return (time.perf_counter()-t)*1000

def bench(p,k,n):
    t=time.perf_counter(); init(p,k,n); create=ms(t)
    t=time.perf_counter(); s=load(p,k) if k=='file' else conn(p); opening=ms(t)
    t=time.perf_counter(); points=[s['rows'][str((i*7919)%n)][1] if k=='file' else s.execute('SELECT val FROM state WHERE id=?',(str((i*7919)%n),)).fetchone()[0] for i in range(1000)]; point=ms(t)
    t=time.perf_counter(); groups=[sum(v for g,v in s['rows'].values() if g==i%20) if k=='file' else s.execute('SELECT sum(val) FROM state WHERE grp=?',(i%20,)).fetchone()[0] for i in range(40)]; group=ms(t)
    if k=='sqlite': s.close()
    lat=[]
    for b in range(30):
        t=time.perf_counter(); mutate(p,k,[(str((b*20+j)*7919%n),1) for j in range(20)]); lat.append(ms(t))
    t=time.perf_counter(); migrate(p,k); migration=ms(t)
    final=load(p,k); size=sum(x.stat().st_size for x in p.parent.iterdir() if x.is_file()); rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return dict(n=n,backend=k,create_ms=create,open_ms=opening,point_1000_ms=point,group_40_ms=group,write_p50_ms=statistics.median(lat),write_p95_ms=sorted(lat)[28],migration_ms=migration,bytes=size,peak_rss_kib=rss,digest=digest(final),read_checksum=sum(points)+sum(groups))

def child(*args): return subprocess.run([sys.executable,__file__,*map(str,args)],capture_output=True,check=False)

def durability(p,k):
    init(p,k,100); base=load(p,k); checks=[]
    def ck(name,v): assert v,name; checks.append(name)
    ck('hard exit before commit',child('mutate',p,k,'before').returncode==73 and load(p,k)==base)
    ck('hard exit after commit',child('mutate',p,k,'after').returncode==74 and load(p,k)['rows']['0'][1]==1)
    s=load(p,k); ck('migration hard exit',child('migrate',p,k).returncode==73 and load(p,k)==s)
    migrate(p,k); ck('migration version and state',load(p,k)==dict(version=2,rows=s['rows']))
    a=subprocess.Popen([sys.executable,__file__,'mutate',str(p),k,'normal']); b=subprocess.Popen([sys.executable,__file__,'mutate',str(p),k,'normal']); ck('two writers complete',a.wait()==b.wait()==0); ck('no lost increments',load(p,k)['rows']['0'][1]==3)
    if k=='sqlite':
        d=conn(p); d.execute('BEGIN IMMEDIATE'); x=child('mutate',p,k,'normal'); ck('busy writer refused',x.returncode!=0 and b'database is locked' in x.stderr); d.rollback(); d.close(); ck('retry after lock',child('mutate',p,k,'normal').returncode==0 and load(p,k)['rows']['0'][1]==4)
        d=conn(p); ck('integrity',d.execute('PRAGMA integrity_check').fetchone()==('ok',)); d.close()
    return checks

if __name__=='__main__':
    if len(sys.argv)>1:
        mode,p,k,*args=sys.argv[1:]; p=Path(p)
        if mode=='bench': print(json.dumps(bench(p,k,int(args[0]))))
        elif mode=='mutate': mutate(p,k,[('0',1)],args[0])
        elif mode=='migrate': migrate(p,k,True)
    else:
        trials=[]; checks={}
        with tempfile.TemporaryDirectory() as root:
            for n in (1000,10000,50000):
                for rep in range(3):
                    for k in ('file','sqlite') if rep%2==0 else ('sqlite','file'):
                        d=Path(root)/f'{n}-{rep}-{k}'; d.mkdir(); x=child('bench',d/'state',k,n); assert x.returncode==0,x.stderr; trials.append(dict(rep=rep,**json.loads(x.stdout)))
                    assert trials[-1]['digest']==trials[-2]['digest'] and trials[-1]['read_checksum']==trials[-2]['read_checksum']
            for k in ('file','sqlite'):
                d=Path(root)/('durable-'+k); d.mkdir(); checks[k]=durability(d/'state',k)
        print(json.dumps(dict(python=sys.version.split()[0],sqlite=sqlite3.sqlite_version,platform=sys.platform,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),trials=trials,durability=checks),indent=2))
