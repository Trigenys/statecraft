import hashlib, heapq, json, math, platform, random, statistics, struct, time
from pathlib import Path
M = (1 << 32) - 1
M64 = (1 << 64) - 1

def lcg(seed):
    while True:
        seed = (1664525 * seed + 1013904223) & M
        yield seed

def pcg(seed, stream=54):
    s, inc = 0, (stream << 1) | 1
    def step():
        nonlocal s
        old = s
        s = (old * 6364136223846793005 + inc) & M64
        x = (((old >> 18) ^ old) >> 27) & M
        r = old >> 59
        return ((x >> r) | (x << ((-r) & 31))) & M
    step(); s = (s + seed) & M64; step()
    while True:
        yield step()

def philox(c, key):
    a,b,d,e = c; k,l = key
    for _ in range(10):
        p = 0xD2511F53*a; q = 0xCD9E8D57*d
        a,b,d,e = ((q>>32)^b^k)&M,q&M,((p>>32)^e^l)&M,p&M
        k=(k+0x9E3779B9)&M; l=(l+0xBB67AE85)&M
    return a,b,d,e

def philox_stream(seed, stream=54):
    i=0
    while True:
        yield from philox((i&M,i>>32,stream,0),(seed&M,seed>>32))
        i+=1

def rng_checks():
    assert tuple(philox((0,0,0,0),(0,0))) == (0x6627e8d5,0xe169c58d,0xbc57ac4c,0x9b00dbd8)
    g=pcg(42); assert [next(g) for _ in range(6)] == [0xa15c02b7,0x7b47f409,0xba1d3330,0x83d2f293,0xbfa4784b,0xcbed606e]
    coords=[(t,a,s) for t in range(8) for a in range(64) for s in range(4)]
    def draw(c):
        t,a,s=c; return philox((t,a,s,0),(42,0))
    expected={c:draw(c) for c in coords}
    random.Random(99).shuffle(coords)
    assert {c:draw(c) for c in coords} == expected
    assert {c:draw(c) for c in coords if c[2]!=2} == {c:v for c,v in expected.items() if c[2]!=2}
    rows=[]
    for name,fn in [('LCG32',lcg),('PCG32',pcg),('Philox4x32-10',philox_stream)]:
        for seed in [1,42,2026]:
            n=200000; g=fn(seed); bins=[0]*256; pair=[0]*4; ones=0; prev=None
            start=time.perf_counter()
            for _ in range(n):
                x=next(g); bit=x&1; bins[x&255]+=1; ones+=bit
                if prev is not None: pair[prev*2+bit]+=1
                prev=bit
            seconds=time.perf_counter()-start
            rows.append(dict(algorithm=name,seed=seed,n=n,ones=ones,low8_chi2=sum((v-n/256)**2/(n/256) for v in bins),low_bit_pairs=pair,seconds=seconds))
    return rows

def workload(n,mode):
    r=random.Random(741); out=[]
    for i in range(n):
        arrival=i*128//n
        if mode=='uniform': due=arrival+r.randrange(128)
        elif mode=='bursty': due=arrival+r.choice([0,1,7,63])
        else: due=arrival+(r.randrange(8) if r.random()<.9 else r.randrange(128,1024))
        out.append((arrival,due,i,i%10==0))
    return out

def execute(events,kind):
    q=[]; buckets={}; keys=[]; cancelled=set(); digest=hashlib.sha256(); count=0; peak=0; live=0; pos=0
    def emit(e):
        nonlocal count,live
        if e[1] in cancelled: cancelled.remove(e[1]); return
        digest.update(struct.pack('<QQ',*e)); count+=1; live-=1
    for tick in range(1152):
        while pos<len(events) and events[pos][0]==tick:
            _,due,i,c=events[pos]; pos+=1
            if kind=='heap': heapq.heappush(q,(due,i))
            elif kind=='scan': q.append((due,i))
            else:
                if due not in buckets: buckets[due]=[]; heapq.heappush(keys,due)
                buckets[due].append(i)
            if c: cancelled.add(i)
            else: live+=1
            peak=max(peak,live)
        if kind=='heap':
            while q and q[0][0]<=tick: emit(heapq.heappop(q))
        elif kind=='scan':
            due=[e for e in q if e[0]<=tick]; q=[e for e in q if e[0]>tick]
            for e in sorted(due): emit(e)
        else:
            while keys and keys[0]<=tick:
                d=heapq.heappop(keys)
                for i in buckets.pop(d): emit((d,i))
    assert pos==len(events) and not q and not keys and not buckets and not cancelled and live==0
    assert count==sum(not e[3] for e in events)
    return digest.hexdigest(),count,peak

def main():
    rng=rng_checks(); sched=[]
    for n in [1000,10000,100000]:
        for mode in ['uniform','bursty','long-tail']:
            events=workload(n,mode); results={}
            for kind in ['scan','heap','bucket']:
                times=[]
                for _ in range(3):
                    t=time.perf_counter(); result=execute(events,kind); times.append(time.perf_counter()-t)
                    if kind in results: assert result==results[kind]
                    results[kind]=result
                sched.append(dict(events=n,distribution=mode,algorithm=kind,median_seconds=statistics.median(times),seconds=times,trace_sha256=result[0],executed=result[1],peak_live=result[2]))
            assert len(set(results.values()))==1
    report=dict(schema=1,platform=platform.platform(),python=platform.python_version(),source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),rng=rng,scheduler=sched,kat='PCG32 and Philox zero/reference vectors passed',coordinate_invariance_cases=2048)
    Path(__file__).with_name('report.json').write_text(json.dumps(report,indent=2)+'\n')
    for r in rng: print(r['algorithm'],r['seed'],round(r['low8_chi2'],2),r['low_bit_pairs'])
    for r in sched: print(r['events'],r['distribution'],r['algorithm'],round(r['median_seconds']*1000,2),r['executed'],r['peak_live'])
if __name__=='__main__': main()
