"""Execute original SynthPop IPF and actual Mesa Agent/Model classes, then compare Rust.
Fictional 2x2 margins, fixed flow events; no census data, empirical rates or legal status."""
import argparse,hashlib,importlib.util,json,subprocess
from pathlib import Path
import numpy as np
import pandas as pd
import mesa
def load_ipf(path):
    spec=importlib.util.spec_from_file_location('upstream_ipf',path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod
def synthesize(ipf):
    joint=pd.Series([35,55,25,85],index=pd.MultiIndex.from_product([['north','south'],['minor','adult']],names=['region','age']))
    margins=pd.Series([1000,1000,700,1300],index=pd.MultiIndex.from_tuples([('region','north'),('region','south'),('age','minor'),('age','adult')]))
    fit,it=ipf.calculate_constraints(margins,joint,tolerance=1e-8)
    a=fit.to_numpy().reshape(2,2)
    assert np.isfinite(a).all() and (a>=0).all()
    np.testing.assert_allclose(a.sum(0),[700,1300],atol=1e-6,rtol=0)
    np.testing.assert_allclose(a.sum(1),[1000,1000],atol=1e-6,rtol=0)
    # Exact balanced rounding specialized to this 2x2 table.
    first=int(np.rint(a[0,0]));counts=[first,1000-first,700-first,300+first]
    assert min(counts)>=0 and counts[0]+counts[2]==700 and sum(counts)==2000
    return counts,it,fit.tolist()
class Cohort(mesa.Agent):
    def __init__(self,model,total,named):
        super().__init__(model);self.total=int(total);self.named=int(named)
class World(mesa.Model):
    def __init__(self,counts):
        super().__init__(rng=20261215)
        self.cohorts=[Cohort(self,n,k) for n,k in zip(counts,[3,8,2,7])]
    def snapshot(self):
        return [(c.total,c.named) for c in self.cohorts]
    def event(self,kind,source,dest,n):
        before=sum(c.total for c in self.cohorts)
        if source is not None:
            c=self.cohorts[source];assert n<=c.total-c.named;c.total-=n
        if dest is not None:self.cohorts[dest].total+=n
        assert sum(c.total for c in self.cohorts)==before+(n if kind=='birth' else -n if kind=='death' else 0)
        assert all(c.total>=c.named for c in self.cohorts)
def simulate(counts):
    m=World(counts);assert len(m.agents)==4
    states=[m.snapshot()]
    for event in [('birth',None,0,12),('death',3,None,3),('migration',0,2,7),('migration',3,1,5),('aging',2,3,8)]:
        m.event(*event);states.append(m.snapshot())
    return states
def main():
    p=argparse.ArgumentParser();p.add_argument('--ipf',type=Path,required=True);p.add_argument('--rust',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    counts,it,fit=synthesize(load_ipf(a.ipf))
    states=simulate(counts);assert states==simulate(counts)
    actual=subprocess.check_output([str(a.rust.resolve()),*map(str,counts)],text=True).splitlines()
    expected=[','.join(f'{n}:{k}' for n,k in state) for state in states]
    assert actual==expected,(actual,expected)
    report={'status':'DEMOGRAPHIC_REFERENCE_PARITY','synthpop_ipf_sha256':hashlib.sha256(a.ipf.read_bytes()).hexdigest(),'mesa':mesa.__version__,'iterations':it,'fit':fit,'integer_cohorts':counts,'snapshots':states,'total_initial':sum(counts),'total_final':sum(n for n,k in states[-1]),'limits':'Four synthetic cohorts, 2x2 rounding only, five fixed residual events. No rates, individual households, named migration/death, country calibration, production persistence or performance claims.'}
    a.out.write_text(json.dumps(report,indent=2));print(json.dumps(report));print('STATECRAFT_DEMOGRAPHY_REFERENCE_OK')
if __name__=='__main__':main()
