"""Research counterfactual analysis: exact, matched period difference-in-differences.
Adapted conceptually from UGS/govSim pair.rs. No UGS runtime or new world model.
Values are synthetic simulation outputs, not real-world forecasts.
"""
from fractions import Fraction
from runtime_reference import require,fingerprint
from copy import deepcopy

def compare(arms,reference,split,window,metrics):
    require(reference in arms and len(arms)>=2,'missing comparator')
    require(type(split) is int and type(window) is int and window>0,'invalid window')
    require(metrics and all(type(k) is str and callable(v) for k,v in metrics.items()),'invalid metrics')
    wanted=tuple(range(split-window,split+window))
    values={}
    for name,rows in sorted(arms.items()):
        require(tuple(sorted(rows))==wanted,'incomplete or misaligned window')
        values[name]={k:[extract(rows[t]) for t in wanted] for k,extract in metrics.items()}
        require(all(type(x) is int for v in values[name].values() for x in v),'noninteger metric')
    base=arms[reference]
    # Require identical pre-intervention evidence, not just matching averages.
    require(all(all(rows[t]==base[t] for t in wanted[:window]) for rows in arms.values()),'unmatched pre-intervention state')
    def avg(v):return Fraction(sum(v),len(v))
    result={}
    for name,v in sorted(values.items()):
        result[name]={}
        for metric,series in v.items():
            b=values[reference][metric]
            pre,post=avg(series[:window]),avg(series[window:])
            delta=(post-pre)-(avg(b[window:])-avg(b[:window]))
            result[name][metric]={'pre':str(pre),'post':str(post),'did':str(delta)}
    return {'split':split,'window':window,'reference':reference,'pre_evidence_hash':fingerprint([base[t] for t in wanted[:window]]),'arms':result}

def matched_run(shock=True):
    """Reuse the actual three-period political economy owner fixture.
    Budget is the intervention parameter; these are matched reruns, not save forks.
    """
    from qualify_political_economy_reference import run
    arms={}
    for name,budget in [('funded','12.00'),('constrained','1.00')]:
        periods,_=run(shock,budget,crises=True)
        arms[name]={21+i:p for i,p in enumerate(periods)}
    metrics={'food_price_cheap':lambda p:p['food_price']['cheap'],
             'food_units':lambda p:sum(p['food_sold'].values()),
             'unmet_food':lambda p:p['unmet'],
             'subsidy_minor_units':lambda p:p['subsidy']}
    # One period before and after the fiscal intervention.
    return compare({name:{t:deepcopy(rows[t]) for t in (22,23)} for name,rows in arms.items()},
                   'constrained',23,1,metrics)
