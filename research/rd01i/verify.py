import hashlib,json,pathlib,subprocess,sys,tempfile,platform
here=pathlib.Path(__file__).resolve().parent
root=here.parent.parent
baseline=json.loads((root/'research/rd01g/evidence/linux-2026-12-06.json').read_text(encoding='utf-8'))
assert len(baseline['states'])==30
subprocess.run(['cargo','test','--workspace','--locked','--offline'],cwd=root,check=True)
with tempfile.TemporaryDirectory() as d:
    p=pathlib.Path(d)
    output=subprocess.check_output(['cargo','run','--locked','--offline','--release','-p','simulation-cli','--',str(p)],cwd=root,text=True)
    rows=[l.split('\t') for l in output.splitlines() if l.startswith('CASE\t')]
    summary=[l.split('\t') for l in output.splitlines() if l.startswith('RD01G_PASS\t')]
    assert len(rows)==30 and len(summary)==1
    assert list(map(int,summary[0][1:]))==baseline['summary']
    states=[]; events=[]
    for row,expected in zip(rows,baseline['states']):
        _,seed,executed,refused,cancelled,pending,size=row
        b=(p/f'state-{int(seed):03}.bin').read_bytes()
        state=dict(seed=int(seed),executed=int(executed),refused=int(refused),cancelled=int(cancelled),pending=int(pending),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
        assert len(b)==int(size) and state==expected,(state,expected)
        states.append(state)
        event=(p/f'events-{int(seed):03}.bin').read_bytes()
        assert event[:8]==b'SCE00001' and int.from_bytes(event[8:16],'little')==int(executed)
        events.append(dict(seed=int(seed),count=int(executed),bytes=len(event),sha256=hashlib.sha256(event).hexdigest()))
report=dict(schema=1,platform=platform.platform(),rustc=subprocess.check_output(['rustc','--version'],text=True).strip(),cargo=subprocess.check_output(['cargo','--version'],text=True).strip(),baseline_matches=len(states),summary=baseline['summary'],states=states,events=events)
text=json.dumps(report,indent=2)+'\n'
(here/'report.json').write_text(text,encoding='utf-8')
print(text,end='')
