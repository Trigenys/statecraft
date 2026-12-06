import concurrent.futures as cf
import hashlib, heapq, json, os, platform, resource, struct, subprocess, sys, time
from pathlib import Path
MASK = 0xffffffff

def eid(i): return (i * 2654435761) & MASK

def deadline(i, tick, mode):
    if mode == 'dense': return tick + 1 + (i * 17 % 31)
    return tick + 1 + ((i * 2654435761) & MASK)

def run(n, mode, kind):
    q, keys, buckets, live = [], [], {}, {}
    h = hashlib.sha256(); executed = cancelled = peak = 0
    def add(d, i):
        live[i] = d
        if kind == 'heap': heapq.heappush(q, (d, i))
        else:
            if d not in buckets:
                buckets[d] = []; heapq.heappush(keys, d)
            heapq.heappush(buckets[d], i)
    def drain(t):
        nonlocal executed
        def emit(d, i):
            nonlocal executed
            if live.get(i) != d: return
            del live[i]; h.update(struct.pack('<QQ', d, i)); executed += 1
        if kind == 'heap':
            while q and q[0][0] <= t: emit(*heapq.heappop(q))
        else:
            while keys and keys[0] <= t:
                d = heapq.heappop(keys); b = buckets.pop(d)
                while b: emit(d, heapq.heappop(b))
    start = time.perf_counter()
    for i in range(n):
        t = i // 10000
        if i % 10000 == 0: drain(t)
        add(deadline(i, t, mode), eid(i))
        if i >= 2500 and i % 5 == 0:
            old = eid(i-2500)
            if old in live: del live[old]; cancelled += 1
        peak = max(peak, len(live))
    drain(1 << 40)
    assert executed + cancelled == n and not live and not q and not keys and not buckets
    return dict(n=n, mode=mode, algorithm=kind, executed=executed, cancelled=cancelled,
                peak_live=peak, trace_sha256=h.hexdigest(), seconds=time.perf_counter()-start,
                process_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

def proposals(args):
    worker, n = args
    return [(deadline(i, i//10000, 'dense'), eid(i)) for i in range(worker,n,4)]

def parallel_check():
    n=100000
    expected=sorted(proposals((0,n))+proposals((1,n))+proposals((2,n))+proposals((3,n)))
    with cf.ProcessPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(proposals,(w,n)) for w in range(4)]
        blocks=[f.result() for f in cf.as_completed(futures)]
    actual=sorted(e for block in blocks for e in block)
    assert expected==actual and len(set(actual))==n
    return dict(proposals=n,workers=4,trace_sha256=hashlib.sha256(b''.join(struct.pack('<QQ',*e) for e in actual)).hexdigest())

def main():
    if len(sys.argv)>1:
        print(json.dumps(run(int(sys.argv[1]),sys.argv[2],sys.argv[3]))); return
    rows=[]
    for n in (10000,100000,1000000):
        for mode in ('dense','sparse'):
            group=[]
            for kind in ('heap','bucket'):
                p=subprocess.run([sys.executable,__file__,str(n),mode,kind],capture_output=True,text=True,check=True)
                row=json.loads(p.stdout); group.append(row); rows.append(row); print(row,flush=True)
            for field in ('trace_sha256','executed','cancelled','peak_live'): assert group[0][field]==group[1][field]
    result=dict(schema=1,platform=platform.platform(),python=platform.python_version(),cpu_count=os.cpu_count(),source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),rows=rows,parallel=parallel_check())
    Path(__file__).with_name('report.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__': main()
