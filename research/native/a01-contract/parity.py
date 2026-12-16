"""Cross-language fixture protocol: compare canonical bytes and exact order, not SHA implementation."""
import argparse,hashlib,json,random,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'db/schema'))
from sealed_command_reference import wire,PROFILE
from runtime_reference import instant

def token(v):
    if v is None:return ['n']
    if type(v) is bool:return ['b1' if v else 'b0']
    if type(v) is int:return ['i'+str(v)]
    if type(v) is str:return ['s'+v.encode().hex()]
    if type(v) is list:return ['a'+str(len(v))]+[t for x in v for t in token(x)]
    if type(v) is dict:return ['o'+str(len(v))]+[t for k,x in v.items() for t in token(k)+token(x)]
    return ['unsupported']
def generate(rng,depth=0):
    options=[None,True,False,rng.randint(-2**63,2**63-1),''.join(chr(rng.randint(32,126)) for _ in range(rng.randrange(20)))]
    if depth<3:
        options.extend([[generate(rng,depth+1) for _ in range(rng.randrange(5))],
                        {f'k{i}':generate(rng,depth+1) for i in reversed(range(rng.randrange(5)))}])
    return rng.choice(options)
def main():
    p=argparse.ArgumentParser();p.add_argument('--binary',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    rng=random.Random(42)
    vectors=[None,True,False,-2**63,2**63-1,2**63,-2**63-1,1.0,'é','\x00','a'*4097,{},[],{'':'x'},{'z':'"\\','a':[1,None]},list(range(257)),['x'*4096]*16,{'k':0}]
    deep=0
    for _ in range(17):deep=[deep]
    vectors.append(deep)
    vectors.extend(generate(rng) for _ in range(1000))
    lines=[];expected=[]
    start=time.perf_counter_ns()
    for v in vectors:
        lines.append('wire '+' '.join(token(v)))
        try:expected.append('OK\t'+wire(v))
        except (ValueError,TypeError):expected.append('ERR')
    phases=['DUE_AUTHORITY','AUTONOMOUS_INTENT','OWNER_EXECUTION','PUBLICATION_OBSERVATION','NARRATIVE_SELECTION']
    for n in (1,10,1000,10000):
        keys=[(rng.randrange(100),rng.choice(phases),rng.randint(-2**31,2**31-1),i+1,f's-{i}') for i in range(n)]
        rng.shuffle(keys)
        lines.append('order '+str(n)+' '+' '.join(f'{t} {ph} {p} {s} {id.encode().hex()}' for t,ph,p,s,id in keys))
        expected.append('OK\t'+','.join(x[4] for x in sorted(keys,key=lambda x:(*instant(x[0],x[1]),x[2],x[3],x[4]))))
    lines.extend(['order 1 -1 OWNER_EXECUTION 0 1 61','order 2 0 OWNER_EXECUTION 0 1 61 0 OWNER_EXECUTION 0 1 62','wire o2 s61 i1 s61 i2'])
    expected.extend(['ERR','ERR','ERR'])
    python_ns=time.perf_counter_ns()-start
    start=time.perf_counter_ns()
    result=subprocess.run([str(args.binary.resolve())],input='\n'.join(lines)+'\n',text=True,encoding='utf-8',capture_output=True,check=True)
    wall_ns=time.perf_counter_ns()-start
    actual=result.stdout.splitlines()
    assert len(actual)==len(expected),(len(actual),len(expected),result.stderr)
    for i,(a,b) in enumerate(zip(actual,expected)):
        assert a==b,(i,repr(a)[:200],repr(b)[:200])
    digest=hashlib.sha256(('\n'.join(actual)+'\n').encode()).hexdigest()
    report={'status':'NATIVE_SUBSET_PARITY_ONLY','profile':PROFILE,'seed':42,'vectors':len(vectors),'cases':len(expected),'order_workloads':[1,10,1000,10000],
            'sha256_of_matching_outputs_python_harness':digest,'python_harness_ns':python_ns,'native_process_wall_ns':wall_ns,'native_report':result.stderr.strip(),
            'limitations':'No native SHA256, JSON ingress, database persistence, Godot, Android, memory or thermal measurements. Timings are not directly comparable.'}
    args.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
