"""Import pinned WPP-derived national indicators, preserving estimates/projections."""
import csv,hashlib,json,sys
from pathlib import Path
from decimal import Decimal
p=Path(sys.argv[1]);raw=p.read_bytes()
assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()=='14ae10117c55b7b6c2732abc3a503eb1def0c4e8'
out=[];seen=set()
with p.open(encoding='utf-8-sig',newline='') as stream:
    for r in csv.DictReader(stream):
        if r['loc_type']!='Country/Area' or r['year'] not in ('2023','2024'):continue
        year=int(r['year']);key=(int(r['loc_id']),year);assert key not in seen;seen.add(key)
        assert r['period']==('estimate' if year==2023 else 'projection')
        values={k:int(r[k]) for k in ('population','births','deaths','net_migration')}
        assert values['population']>0 and values['births']>=0 and values['deaths']>=0
        # Annual crude ratios in ppm, not age-specific transition probabilities.
        ratios={k:int(Decimal(values[k])*1000000/Decimal(values['population'])) for k in ('births','deaths','net_migration')}
        out.append({'loc_id':key[0],'iso3':r['iso3'],'year':year,'period':r['period'],**values,'crude_per_million':ratios})
assert len(out)==474 and len({r['loc_id'] for r in out})==237
assert any(r['iso3']=='CMR' and r['year']==2023 for r in out)
report={'status':'NATIONAL_INDICATOR_PACK_CANDIDATE','source_revision':'ac1b6168e969b435827f625b5fb9b2bd7d967e99','source_sha256':hashlib.sha256(raw).hexdigest(),'attribution':'United Nations, Department of Economic and Social Affairs, Population Division (2024). World Population Prospects 2024, Online Edition. Derived from datasets/world-population-prospects (includes 2026 Togo correction).','license':'CC BY 3.0 IGO','license_url':'https://creativecommons.org/licenses/by/3.0/igo/','limits':'2023 estimates, 2024 medium projections. Mid-year population denominator; net migration is not gross immigration/emigration. No age-specific calibration or real household controls. Game scenario rates remain separate.','rows':sorted(out,key=lambda r:(r['loc_id'],r['year']))}
Path(sys.argv[2]).write_text(json.dumps(report,indent=2))
print('STATECRAFT_WPP_PACK_OK',len(out),237)
