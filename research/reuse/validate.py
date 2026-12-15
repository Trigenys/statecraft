"""Validate registry and conservatively report resolved Cargo manifest license declarations.
Not a legal review, not a vulnerability scan or verified SPDX SBOM."""
import json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
a=json.loads((root/'engine-reuse.json').read_text())
engines={x['id'] for x in a['engines']};sources={x['id'] for x in a['sources']}
assert len(engines)==len(a['engines'])==16
assert len(sources)==len(a['sources'])==a['counting']['total_repositories']==24
realms='WT GT PD CA CL EP LG PA JA PF MM EE BM IP MO SO DT EC CN SP'.split()
assert sorted(x['realm'] for x in a['realm_coverage'])==sorted(realms)
assert all(x['lead'] in engines for x in a['realm_coverage'])
assert all(set(x['sources'])<=sources for x in a['engines'])
assert all(re.fullmatch('[a-f0-9]{40}',x['revision']) for x in a['sources'])
assert all(re.fullmatch('[a-f0-9]{40}',x['candidate']['revision']) for x in a['sources'] if 'candidate' in x)
print('STATECRAFT_REUSE_REGISTRY_OK')
if len(sys.argv)>1:
    meta=json.loads(Path(sys.argv[1]).read_text())
    allowed={'MIT','Apache-2.0','BSD-2-Clause','BSD-3-Clause','ISC','CC0-1.0','Zlib','Unicode-3.0','Unicode-DFS-2016','BSL-1.0','0BSD','Unlicense'}
    report=[]
    for p in meta['packages']:
        if p['name']=='statecraft-reuse-qualification':continue
        license=p.get('license') or ''
        # Conservative declaration gate: every atom must be recognized, even for OR.
        normalized=license.replace('Apache-2.0 WITH LLVM-exception','Apache-2.0')
        atoms=set(re.findall(r'[A-Za-z0-9][A-Za-z0-9.+-]*',normalized))-{'AND','OR'}
        ok=bool(atoms) and atoms<=allowed and 'WITH' not in normalized
        # This exact dual/triple-license declaration offers MIT or Apache-2.0.
        # Select MIT for this package, not LGPL, without broadening the allowlist.
        selected=None
        if p['name']=='r-efi' and license=='MIT OR Apache-2.0 OR LGPL-2.1-or-later':
            selected='MIT';ok=True
        report.append({'selected_license':selected,'name':p['name'],'version':p['version'],'source':p['source'],'license':license,'manifest_license_pass':ok})
    Path('license-report.json').write_text(json.dumps(report,indent=2))
    rejected=[p for p in report if not p['manifest_license_pass']]
    if rejected:raise SystemExit('License review required: '+json.dumps(rejected))
    print('STATECRAFT_REUSE_LICENSE_DECLARATIONS_OK',len(report))
