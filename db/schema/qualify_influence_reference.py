"""Feed actual public economic appraisal evidence into native influence lab.
The edges are trusted fictional contacts, not inferred relationships or real people.
No mutation of appraisal, knowledge, memory, or election owner records.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from qualify_political_economy_reference import run

def main():
    periods,checks,rows=run(True,'12.00',social=True,crises=True)
    by_actor={a:trust for a,fact,stress,trust in rows if fact=='public-economy-23'}
    assert set(by_actor)=={'a','b'}
    opinion={a:100*value for a,value in by_actor.items()}
    opinion['outsider']=5000
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'graph.tsv'
        lines=[f"actor\t{a}\t{opinion[a]}\t{'false' if a=='outsider' else 'true'}" for a in sorted(opinion)]
        lines+=['edge\ta\tb\t10000','edge\tb\ta\t10000','edge\ta\toutsider\t10000']
        path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
        output=subprocess.check_output([sys.argv[1],str(path)],text=True)
        actual={a:int(n) for a,n in (line.split('\t') for line in output.splitlines())}
        def toward(a,b):
            diff=opinion[b]-opinion[a]
            return opinion[a]+(abs(diff)//2)*(1 if diff>=0 else -1)
        assert actual=={'a':toward('a','b'),'b':toward('b','a'),'outsider':5000}
        assert output==subprocess.check_output([sys.argv[1],str(path)],text=True)
    print(json.dumps({'status':'STATECRAFT_INFLUENCE_REFERENCE_OK','before':opinion,'after':actual},sort_keys=True))
if __name__=='__main__':main()
