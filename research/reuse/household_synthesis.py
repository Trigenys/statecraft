"""PopulationSim smart_round plus OR-Tools exact household/person controls.
Fictional template weights, not empirically fitted national households."""
import importlib.util,json,sys,hashlib
from pathlib import Path
import numpy as np
from ortools.sat.python import cp_model
source=Path(sys.argv[1]);spec=importlib.util.spec_from_file_location('upstream_smart_round',source)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
# (adults, minors), fractional template weights scaled to hundredths.
templates=[(1,0),(2,0),(1,1),(2,2)]
weights=[10040,19960,10040,9960]
def solve(target):
    n,a,m=target
    floors=np.array([v//100 for v in weights]);remainders=np.array([v%100 for v in weights])/100
    hint=mod.smart_round(floors,remainders,n,tie_break_by_position=True)
    model=cp_model.CpModel();x=[model.new_int_var(0,n,f'h{i}') for i in range(len(templates))]
    model.add(sum(x)==n);model.add(sum(v*t[0] for v,t in zip(x,templates))==a);model.add(sum(v*t[1] for v,t in zip(x,templates))==m)
    errors=[]
    for i,v in enumerate(x):
        e=model.new_int_var(0,100*n+max(weights),f'e{i}');model.add_abs_equality(e,100*v-weights[i]);errors.append(e)
        if 0<=int(hint[i])<=n:model.add_hint(v,int(hint[i]))
    model.minimize(sum(errors))
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=20261215;solver.parameters.max_time_in_seconds=10
    status=solver.solve(model)
    if status==cp_model.INFEASIBLE:return None
    assert status==cp_model.OPTIMAL,solver.status_name(status)
    result=[solver.value(v) for v in x]
    assert sum(result)==n and sum(v*t[0] for v,t in zip(result,templates))==a and sum(v*t[1] for v,t in zip(result,templates))==m
    return result
counts=solve((500,800,300));assert counts==solve((500,800,300))
assert solve((500,100,300)) is None
households=[];person=0
for i,count in enumerate(counts):
    for _ in range(count):
        members=[]
        for age,n in [('adult',templates[i][0]),('minor',templates[i][1])]:
            for _ in range(n):person+=1;members.append({'id':person,'age_class':age})
        households.append({'id':len(households)+1,'members':members})
assert len(households)==500 and person==1100
Path(sys.argv[2]).write_text(json.dumps({'status':'EXACT_FICTIONAL_HOUSEHOLD_CONTROLS','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'counts':counts,'households':households,'limits':'Four synthetic template types; no empirical microdata or national fit.'}))
print('STATECRAFT_HOUSEHOLD_SYNTHESIS_OK',counts,len(households),person)
