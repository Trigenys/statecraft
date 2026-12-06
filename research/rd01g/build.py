"""Assemble pinned prior experimental fixtures without changing their evidence identity."""
import hashlib, json, pathlib, re, subprocess, tempfile, platform
ROOT=pathlib.Path(__file__).resolve().parent
def blob(path):
    b=path.read_bytes().replace(b'\r\n',b'\n')
    return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def main():
    c=ROOT.parent/'rd01f'/'commands.rs'; p=ROOT.parent/'rd01c'/'candidate.rs'
    assert blob(c)=='06343c2797b4191a6e2c98c9ab45a16241813c41'
    assert blob(p)=='0fdb6f9dcf6b65be0ea2f6a279c3257f8d3e6079'
    s=c.read_text(encoding='utf-8')
    assert s.count('\nfn main(){')==1
    s=s.replace('\nfn main(){','\n#[allow(dead_code)]\nfn fixture_main(){')
    x=p.read_text(encoding='utf-8')
    rng=x[x.index('fn philox('):x.index('fn drain(')]
    combined=s+'\n'+rng+'\n'+(ROOT/'integration.rs').read_text(encoding='utf-8')
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); source=d/'kernel.rs'; source.write_bytes(combined.encode())
        exe=d/('kernel.exe' if platform.system()=='Windows' else 'kernel')
        subprocess.run(['rustc','--edition=2021','-O',str(source),'-o',str(exe)],check=True)
        out=subprocess.check_output([str(exe),str(d/'states')],text=True)
        rows=[l.split('\t') for l in out.splitlines() if l.startswith('CASE\t')]
        summary=[l.split('\t') for l in out.splitlines() if l.startswith('RD01G_PASS\t')]
        assert len(rows)==30 and len(summary)==1
        states=[]
        for row in rows:
            _,seed,executed,refused,cancelled,pending,size=row
            b=(d/'states'/f'state-{int(seed):03}.bin').read_bytes()
            assert len(b)==int(size)
            states.append(dict(seed=int(seed),executed=int(executed),refused=int(refused),cancelled=int(cancelled),pending=int(pending),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
        assert sum(r['executed']+r['cancelled']+r['pending'] for r in states)==30*(5+120*8)
        report=dict(schema=1,rustc=subprocess.check_output(['rustc','--version'],text=True).strip(),platform=platform.platform(),assembly_sha256=hashlib.sha256(combined.encode()).hexdigest(),summary=list(map(int,summary[0][1:])),states=states)
        text=json.dumps(report,indent=2)+'\n';(ROOT/'report.json').write_text(text,encoding='utf-8');print(text,end='')
if __name__=='__main__':main()
