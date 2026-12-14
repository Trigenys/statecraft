"""Verify the R03 exit ledger against actual research DDL and candidate model.
This check proves inventory/traceability, never R03/G2 acceptance.
"""
import ast
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def load(path): return json.loads((ROOT/path).read_text(encoding='utf-8'))

def main():
    ledger=load('docs/data/r03-reconciliation-ledger.json')
    mld=load('docs/data/mld-model.json')
    gates=load('docs/data/mld-d04-gates.json')
    owner=load('docs/data/d05-owner-ledger.json')
    physical=load('db/schema/physical-map.json')
    canonical={r['name'] for r in mld['relations']}
    assert ledger['status']=='R03_EXIT_BLOCKED'
    actual={}
    for path in sorted((ROOT/'db/schema').glob('*_reference.py')):
        # Extract literal strings from Python syntax, not comments or documentation.
        for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
            if isinstance(node,ast.Constant) and isinstance(node.value,str):
                for match in re.finditer(r'CREATE TABLE (r03_\w+)\(([\s\S]*?)\n\) STRICT;',node.value):
                    name=match[1]
                    assert name not in actual,name
                    pk=re.search(r'PRIMARY KEY\(([^)]+)\)',match[2])
                    assert pk and pk[1].split(',')[0].strip()=='world_id',name
                    actual[name]=(path.relative_to(ROOT).as_posix(),set(x.strip('"') for x in re.findall(r'REFERENCES ("?\w+"?)\(',match[2])))
    proposed={e['table']:e for e in ledger['extensions']}
    assert len(proposed)==len(ledger['extensions'])
    assert set(actual)==set(proposed),(sorted(set(actual)-set(proposed)),sorted(set(proposed)-set(actual)))
    assert not canonical&set(actual),'research table in canonical MLD'
    sql=(ROOT/'db/schema/001_baseline.sql').read_text(encoding='utf-8')
    assert not re.search(r'CREATE TABLE "?r03_',sql),'research table in baseline DDL'
    realms={r['realm'] for r in mld['relations']}
    for name,e in proposed.items():
        path,targets=actual[name]
        assert e['source']==path and targets<=canonical|set(actual),(name,targets-canonical-set(actual))
        assert e['owner'] in realms and set(e['review'])<=realms and e['owner'] in e['review'],name
        assert e['reuse'] and set(e['reuse'])<=canonical,name
        assert e['disposition'] in {'PROPOSE_CONCEPT','EXTEND_EXISTING','SPLIT_RECONCILE'},name
        assert e['status']=='PROPOSED_NOT_RATIFIED' and e['reason'],name
    expected={'canonicalRelations':len(canonical),'fieldGates':len(gates['fields']),
        'foundationGates':sum(x['classification']=='SLICE_OR_FOUNDATION' for x in gates['fields']),
        'extensionGates':sum(x['classification']=='EXTENSION_CANDIDATE' for x in gates['fields']),
        'blockedTables':len(physical['blocked']),'openOwnerContracts':sum(x['status']=='OPEN' for x in owner['contracts'])}
    assert all(ledger['baseline'][k]==v for k,v in expected.items()),'stale reconciliation ledger: review source changes'
    assert all(x['state']=='OPEN' for x in ledger['exitCriteria']),'exit requires explicit review, not this audit'
    print(json.dumps({'status':'R03_INVENTORY_VERIFIED_NOT_ACCEPTED','research_tables':len(actual),'dispositions':{k:sum(e['disposition']==k for e in proposed.values()) for k in sorted({e['disposition'] for e in proposed.values()})},**expected,'exit_criteria_open':len(ledger['exitCriteria'])},indent=2))
if __name__=='__main__':main()
