"""Validated aggregate household controls; never substitute fictitious values for missing data.
Normalized input contract only, not a parser for the uninspected UN workbook."""
from dataclasses import dataclass
from decimal import Decimal
@dataclass(frozen=True)
class Control:
    iso3:str
    year:int
    source:str
    size_shares:tuple
def parse(row):
    iso=row['iso3'];year=int(row['year']);source=row['source'].strip()
    if len(iso)!=3 or not iso.isascii() or not iso.isalpha() or iso!=iso.upper() or not 1900<=year<=2026 or not source:raise ValueError('invalid provenance')
    shares=tuple(Decimal(str(row[k])) for k in ('one','two_three','four_five','six_plus'))
    if any(not x.is_finite() or x<0 or x>100 for x in shares) or abs(sum(shares)-100)>Decimal('0.2'):raise ValueError('invalid shares')
    return Control(iso,year,source,shares)
def select(rows,iso3,scenario_year):
    eligible=[r for r in rows if r.iso3==iso3 and r.year<=scenario_year]
    if not eligible:return None
    latest=max(r.year for r in eligible)
    matched=[r for r in eligible if r.year==latest]
    if len(matched)!=1:raise ValueError('ambiguous household controls')
    return matched[0]
