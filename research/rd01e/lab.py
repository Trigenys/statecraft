"""RD-01E: synthetic single-writer durability and command replay comparison."""
import hashlib,json,os,platform,random,sqlite3,statistics,subprocess,sys,tempfile,time
from pathlib import Path

def enc(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(x): return hashlib.sha256(enc(x)).hexdigest()
def initial(n): return {'seq':0,'balance':[1000]*n,'accepted':0,'rejected':0,'trace':'0'*64}
def apply(s,batch):
    for seq,a,b,amt in batch:
        if seq!=s['seq']+1: raise ValueError('sequence')
        if not (0<=a<len(s['balance']) and 0<=b<len(s['balance']) and a!=b and amt>0): raise ValueError('invalid command')
        ok=s['balance'][a]>=amt
        if ok: s['balance'][a]-=amt; s['balance'][b]+=amt
        s['accepted' if ok else 'rejected']+=1
        s['seq']=seq; s['trace']=sha([s['trace'],seq,a,b,amt,ok])
    return s

def commands(n):
    r=random.Random(42); return [[(i+1,a,(a+1+r.randrange(n-1))%n,2000 if i%7==0 else 1+r.randrange(100)) for i in range(k,k+50) for a in [r.randrange(n)]] for k in range(0,5000,50)]
def envelope(s): return enc({'schema':1,'state':s,'sha256':sha(s)})
def decode(blob):
    e=json.loads(blob); s=e['state']
    if e['schema']!=1 or sha(s)!=e['sha256'] or sum(s['balance'])!=1000*len(s['balance']) or min(s['balance'])<0 or s['accepted']+s['rejected']!=s['seq']: raise ValueError('snapshot invariant')
    return s

def snap(root,s):
    tmp=root/'pending.tmp'; target=root/f"slot{(s['seq']//50)%2}.json"
    with tmp.open('wb') as f: f.write(envelope(s)); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,target)
    if os.name=='posix':
        fd=os.open(root,os.O_RDONLY)
        try: os.fsync(fd)
        finally: os.close(fd)
def connect(root):
    c=sqlite3.connect(root/'save.db',isolation_level=None); c.execute('PRAGMA journal_mode=WAL'); c.execute('PRAGMA synchronous=FULL'); return c

def setup(root,s,kind):
    if kind=='files': snap(root,s); return None
    c=connect(root); c.execute('BEGIN IMMEDIATE'); c.execute('CREATE TABLE checkpoint(seq INTEGER PRIMARY KEY, payload BLOB NOT NULL)'); c.execute('CREATE TABLE commands(seq INTEGER PRIMARY KEY, payload BLOB NOT NULL, digest TEXT NOT NULL)'); c.execute('INSERT INTO checkpoint VALUES(?,?)',(0,envelope(s))); c.execute('PRAGMA user_version=1'); c.commit(); return c

def save(root,c,s,batch,kind,cut=''):
    if kind=='files': snap(root,s); return
    c.execute('BEGIN IMMEDIATE')
    if kind=='journal':
        c.executemany('INSERT INTO commands VALUES(?,?,?)',[(row[0],enc(row),sha(row)) for row in batch])
    if kind=='sqlite' or s['seq']%500==0:
        c.execute('INSERT INTO checkpoint VALUES(?,?)',(s['seq'],envelope(s))); c.execute('DELETE FROM checkpoint WHERE seq<?',(s['seq'],))
        if kind=='journal': c.execute('DELETE FROM commands WHERE seq<=?',(s['seq'],))
    if cut=='before_commit': os._exit(73)
    c.commit()
    if cut=='after_commit': os._exit(73)

def load(root,kind):
    if kind=='files':
        candidates=[]
        for p in root.glob('slot*.json'):
            try: candidates.append(decode(p.read_bytes()))
            except (ValueError,KeyError,TypeError): pass
        if not candidates: raise ValueError('no valid snapshot')
        return max(candidates,key=lambda s:s['seq'])
    c=connect(root)
    try:
        if c.execute('PRAGMA user_version').fetchone()[0]!=1: raise ValueError('unsupported schema')
        s=decode(c.execute('SELECT payload FROM checkpoint ORDER BY seq DESC LIMIT 1').fetchone()[0]); rows=[]
        for seq,p,h in c.execute('SELECT seq,payload,digest FROM commands ORDER BY seq'):
            row=json.loads(p)
            if row[0]!=seq or sha(row)!=h: raise ValueError('command integrity')
            rows.append(row)
        return apply(s,rows)
    finally: c.close()

def size(root): return sum(p.stat().st_size for p in root.iterdir() if p.is_file())
def benchmark(n,kind):
    bs=commands(n); s=initial(n); reference=initial(n)
    for b in bs: apply(reference,b)
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); c=setup(root,s,kind); samples=[]; peak=size(root)
        for batch in bs:
            apply(s,batch); t=time.perf_counter(); save(root,c,s,batch,kind); samples.append(time.perf_counter()-t); peak=max(peak,size(root))
            if s['seq'] in (50,550,2550,4950): assert load(root,kind)==s
        if c: c.close()
        t=time.perf_counter(); restored=load(root,kind); recovery=time.perf_counter()-t
        assert restored==reference and restored['rejected']>0
        return dict(n=n,kind=kind,commits=len(bs),commit_median_ms=statistics.median(samples)*1000,commit_p95_ms=sorted(samples)[94]*1000,commit_total_ms=sum(samples)*1000,peak_bytes=peak,final_bytes=size(root),recovery_ms=recovery*1000,hash=sha(restored),accepted=s['accepted'],rejected=s['rejected'])

def child(root,kind,cut):
    s=load(root,kind); b=commands(len(s['balance']))[s['seq']//50]; apply(s,b); c=connect(root); save(root,c,s,b,kind,cut)
def crash_checks():
    rows=[]
    for kind in ('sqlite','journal'):
        for start in (50,450):
            for cut in ('before_commit','after_commit'):
                with tempfile.TemporaryDirectory() as d:
                    root=Path(d); s=initial(1000); c=setup(root,s,kind); bs=commands(1000)
                    for batch in bs[:start//50]: apply(s,batch); save(root,c,s,batch,kind)
                    c.close(); expected=sha(s); newer=sha(apply(s,bs[start//50])); p=subprocess.run([sys.executable,__file__,'child',d,kind,cut]); assert p.returncode==73
                    recovered=load(root,kind); assert sha(recovered)==(newer if cut=='after_commit' else expected)
                    rows.append(dict(kind=kind,cut=cut,start=start,recovered=recovered['seq']))
    return rows

def migrate(root,fail=False):
    c=connect(root)
    try:
        c.execute('BEGIN IMMEDIATE'); assert c.execute('PRAGMA user_version').fetchone()[0]==1
        c.execute('CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL)'); c.execute("INSERT INTO metadata VALUES('model','rd01e-v1')"); c.execute('PRAGMA user_version=2')
        if fail: raise RuntimeError('injected migration failure')
        c.commit()
    except RuntimeError: c.rollback(); return False
    finally: c.close()
    return True

def migration_check():
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); s=initial(1000); c=setup(root,s,'journal'); b=commands(1000)[0]; apply(s,b); save(root,c,s,b,'journal'); c.close(); assert not migrate(root,True); assert load(root,'journal')==s
        assert migrate(root); c=connect(root); assert c.execute('PRAGMA user_version').fetchone()[0]==2; assert c.execute('SELECT value FROM metadata').fetchone()[0]=='rd01e-v1'; assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'; c.close()
        try: load(root,'journal')
        except ValueError: pass
        else: raise AssertionError('old reader accepted new schema')
        return {'failed_migration_rollback':True,'successful_schema_change':True,'old_reader_rejects_v2':True}

def main():
    rows=[]
    for n in (1000,10000,100000):
        group=[benchmark(n,k) for k in ('files','sqlite','journal')]; assert len({r['hash'] for r in group})==1; rows.extend(group)
        for r in group: print(r,flush=True)
    report=dict(schema=1,platform=platform.platform(),python=platform.python_version(),sqlite=sqlite3.sqlite_version,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),rows=rows,crashes=crash_checks(),migration=migration_check())
    Path(__file__).with_name('report.json').write_text(json.dumps(report,indent=2)+'\n'); print('RD01E PASS',len(rows),len(report['crashes']))
if __name__=='__main__':
    if len(sys.argv)>1: child(Path(sys.argv[2]),sys.argv[3],sys.argv[4])
    else: main()
