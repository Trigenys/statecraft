"""RD-01D: single-writer, two-generation snapshot experiment (Python 3.11+)."""
import hashlib
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import platform

MAX = 16 * 1024 * 1024

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')

def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()

def unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError('duplicate key')
        out[key] = value
    return out

def validate(s):
    if set(s) != {'seed','tick','next_id','balances','queue','trace','executed','rejected'}:
        raise ValueError('unknown state schema')
    for k in ('seed','tick','next_id','executed','rejected'):
        if type(s[k]) is not int or s[k] < 0: raise ValueError('integer field')
    b = s['balances']
    if not isinstance(b,list) or not 2 <= len(b) <= 100000 or any(type(v) is not int or v<0 for v in b) or sum(b)!=1000*len(b):
        raise ValueError('balance invariant')
    if not isinstance(s['trace'],str) or len(s['trace'])!=64 or any(c not in '0123456789abcdef' for c in s['trace']):
        raise ValueError('trace')
    q=s['queue']; ids=set()
    if not isinstance(q,list): raise ValueError('queue')
    for e in q:
        if not isinstance(e,list) or len(e)!=5 or any(type(v) is not int for v in e): raise ValueError('event schema')
        due, i, a, z, amt=e
        if due<=s['tick'] or not 1<=i<s['next_id'] or i in ids or not 0<=a<len(b) or not 0<=z<len(b) or a==z or not 1<=amt<=100:
            raise ValueError('event invariant')
        ids.add(i)
    if q!=sorted(q) or s['executed']+s['rejected']+len(q)!=s['next_id']-1:
        raise ValueError('order or count invariant')

def initial(seed,n):
    return dict(seed=seed,tick=0,next_id=1,balances=[1000]*n,queue=[],trace='0'*64,executed=0,rejected=0)

def advance(s, until):
    # Stateless SHA-256-derived fixture, not a proposed production RNG.
    for t in range(s['tick']+1,until+1):
        for j in range(16):
            v=hashlib.sha256(f"{s['seed']}:{t}:{j}".encode()).digest()
            a=int.from_bytes(v[:4],'little')%len(s['balances'])
            z=(a+1+int.from_bytes(v[4:8],'little')%(len(s['balances'])-1))%len(s['balances'])
            s['queue'].append([t+1+v[8]%7,s['next_id'],a,z,1+v[9]%100]); s['next_id']+=1
        s['queue'].sort(); pending=[]
        for e in s['queue']:
            due,i,a,z,amt=e
            if due>t: pending.append(e); continue
            ok=s['balances'][a]>=amt
            if ok:
                s['balances'][a]-=amt; s['balances'][z]+=amt; s['executed']+=1
            else: s['rejected']+=1
            s['trace']=digest([s['trace'],e,ok])
        s['queue']=pending; s['tick']=t
    validate(s); return s

def decode(path):
    with path.open('rb') as f: raw=f.read(MAX+1)
    if len(raw)>MAX: raise ValueError('oversized')
    e=json.loads(raw,object_pairs_hook=unique)
    if set(e)!={'body','sha256'} or digest(e['body'])!=e['sha256']: raise ValueError('checksum')
    body=e['body']
    if set(body)!={'schema','model','generation','state'} or body['schema']!=1 or body['model']!='rd01d-v1' or type(body['generation']) is not int or body['generation']<1:
        raise ValueError('version or generation')
    validate(body['state']); return body

def load(root):
    valid=[]; errors=[]
    for p in (root/'slot0.json',root/'slot1.json'):
        if not p.exists(): continue
        try: valid.append(decode(p))
        except (ValueError,TypeError,KeyError,AttributeError,OSError) as exc: errors.append(p.name+': '+str(exc))
    if not valid: raise ValueError('no valid snapshot')
    valid.sort(key=lambda b:b['generation'])
    if len(valid)==2 and valid[0]['generation']==valid[1]['generation'] and valid[0]!=valid[1]: raise ValueError('conflicting generations')
    return valid[-1], errors

def save(root,s,g,cut=''):
    validate(s)
    body=dict(schema=1,model='rd01d-v1',generation=g,state=s)
    raw=canonical(dict(body=body,sha256=digest(body)))
    if len(raw)>MAX: raise ValueError('oversized')
    tmp=root/'pending.tmp'; target=root/f'slot{g%2}.json'
    def stop(label):
        if cut==label: os._exit(73)
    with tmp.open('wb') as f:
        f.write(raw[:len(raw)//2]); f.flush(); stop('partial')
        f.write(raw[len(raw)//2:]); f.flush(); stop('before_fsync')
        os.fsync(f.fileno()); stop('after_fsync')
    os.replace(tmp,target); stop('after_replace')
    # Directory fsync is tested on POSIX; Windows durability not established here.
    if os.name=='posix':
        fd=os.open(root,os.O_RDONLY)
        try: os.fsync(fd)
        finally: os.close(fd)
    stop('after_dirsync')

def child(root,cut):
    b,_=load(root); s=advance(b['state'],b['state']['tick']+12); save(root,s,b['generation']+1,cut)

def main():
    start=time.perf_counter(); replay=[]; crashes=[]; corruption=[]
    for n in (1000,10000,100000):
        for seed in (1,42,2026):
            final=advance(initial(seed,n),120)
            with tempfile.TemporaryDirectory() as d:
                p=pathlib.Path(d); s=initial(seed,n)
                for g,t in enumerate((17,60,101),1):
                    advance(s,t); save(p,s,g); b,err=load(p); assert not err and b['generation']==g and b['state']==s; s=b['state']
                assert advance(s,120)==final
            replay.append(dict(n=n,seed=seed,checkpoints=3,state_sha256=digest(final),pending=len(final['queue']),executed=final['executed'],rejected=final['rejected']))
    for cut in ('partial','before_fsync','after_fsync','after_replace','after_dirsync'):
        for generation in (1,2,3):
            with tempfile.TemporaryDirectory() as d:
                p=pathlib.Path(d); s=initial(42,1000)
                for g in range(1,generation+1): save(p,advance(s,g*12),g)
                previous=digest(s); expected=digest(advance(s,(generation+1)*12))
                proc=subprocess.run([sys.executable,__file__,'--child',str(p),cut],check=False)
                assert proc.returncode==73
                b,errors=load(p); want=generation+(cut in ('after_replace','after_dirsync'))
                assert b['generation']==want and digest(b['state'])==(expected if want>generation else previous)
                assert advance(b['state'],120)==advance(initial(42,1000),120)
                crashes.append(dict(cut=cut,previous=generation,recovered=want,replay_match=True))
    for mode in ('truncate','bad_checksum','bad_schema','bad_balance','duplicate_key','bad_order','duplicate_id','both_corrupt'):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d); s=initial(1,1000); save(p,advance(s,12),1); save(p,advance(s,24),2)
            target=p/'slot0.json'; e=json.loads(target.read_bytes())
            if mode=='truncate': target.write_bytes(b'{')
            elif mode=='duplicate_key': target.write_bytes(b'{"body":{},"body":{},"sha256":"x"}')
            elif mode=='both_corrupt': target.write_bytes(b'{'); (p/'slot1.json').write_bytes(b'{')
            else:
                if mode=='bad_checksum': e['sha256']='0'*64
                else:
                    if mode=='bad_schema': e['body']['schema']=999
                    elif mode=='bad_balance': e['body']['state']['balances'][0]+=1
                    elif mode=='bad_order': e['body']['state']['queue'].reverse()
                    elif mode=='duplicate_id': e['body']['state']['queue'][1][1]=e['body']['state']['queue'][0][1]
                    e['sha256']=digest(e['body'])
                target.write_bytes(canonical(e))
            if mode=='both_corrupt':
                try: load(p)
                except ValueError: pass
                else: raise AssertionError('must fail closed')
                corruption.append(dict(mode=mode,result='rejected'))
            else:
                b,errors=load(p); assert b['generation']==1 and errors
                assert advance(b['state'],120)==advance(initial(1,1000),120)
                corruption.append(dict(mode=mode,result='fallback+replay'))
    report=dict(schema=1,platform=platform.platform(),python=platform.python_version(),source_sha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),replay=replay,crashes=crashes,corruption=corruption,seconds=time.perf_counter()-start)
    pathlib.Path(__file__).with_name('report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f"replay {len(replay)}/9, checkpoints {sum(r['checkpoints'] for r in replay)}, interruptions {len(crashes)}/15, corruption {len(corruption)}/8, {report['seconds']:.3f}s")
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--child': child(pathlib.Path(sys.argv[2]),sys.argv[3])
    else: main()
