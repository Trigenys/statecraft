"""Portable comparator against the measured Python baseline. Requires rustc on PATH."""
import hashlib, json, pathlib, platform, subprocess, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent

def main():
    baseline=json.loads((ROOT/'report.json').read_text())
    rows=baseline['rows']
    assert len(rows)==12 and len({(r['n'],r['mode'],r['algorithm']) for r in rows})==12
    result={'rustc':subprocess.check_output(['rustc','--version'],text=True).strip(),
            'platform':platform.platform(),'candidate_sha256':hashlib.sha256((ROOT/'candidate.rs').read_bytes()).hexdigest(),
            'baseline_sha256':hashlib.sha256((ROOT/'report.json').read_bytes()).hexdigest(),'rows':[]}
    with tempfile.TemporaryDirectory() as tmp:
        exe=pathlib.Path(tmp)/('candidate.exe' if platform.system()=='Windows' else 'candidate')
        subprocess.run(['rustc','--edition=2021','-O',str(ROOT/'candidate.rs'),'-o',str(exe)],check=True)
        trace=pathlib.Path(tmp)/'trace.bin'
        for r in rows:
            start=time.perf_counter()
            output=subprocess.check_output([str(exe),str(r['n']),r['mode'],r['algorithm'],str(trace)],text=True)
            elapsed=time.perf_counter()-start
            counts=list(map(int,output.strip().split(',')))
            with trace.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
            match=counts==[r['executed'],r['cancelled'],r['peak_live']] and digest==r['trace_sha256']
            result['rows'].append(dict(n=r['n'],mode=r['mode'],algorithm=r['algorithm'],counts=counts,trace_sha256=digest,match=match,seconds=elapsed))
            print(r['n'],r['mode'],r['algorithm'],'MATCH' if match else 'MISMATCH',flush=True)
    result['matches']=sum(r['match'] for r in result['rows'])
    dest=ROOT/'rust-report.json'
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(f"{result['matches']}/12; {dest}")
    if result['matches']!=12: raise SystemExit(1)
if __name__=='__main__': main()
