import json
from fractions import Fraction
from counterfactual_reference import compare,matched_run
def rejects(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('expected rejection')
def main():
    arms={'control':{1:{'x':4},2:{'x':6},3:{'x':8},4:{'x':10}},
          'a':{1:{'x':4},2:{'x':6},3:{'x':11},4:{'x':12}},
          'b':{1:{'x':4},2:{'x':6},3:{'x':7},4:{'x':9}}}
    metrics={'x':lambda p:p['x']}
    out=compare(arms,'control',3,2,metrics)
    assert out['arms']['a']['x']['did']=='5/2'
    assert out['arms']['b']['x']['did']=='-1'
    assert out==compare(dict(reversed(list(arms.items()))),'control',3,2,metrics)
    rejects(lambda:compare({'control':arms['control'],'a':{**arms['a'],1:{'x':5}}},'control',3,2,metrics))
    rejects(lambda:compare({'control':arms['control'],'a':{1:{'x':4}}},'control',3,2,metrics))
    actual=matched_run()
    assert Fraction(actual['arms']['funded']['food_price_cheap']['did'])<0
    assert actual['arms']['funded']['subsidy_minor_units']['did']=='1200'
    assert actual==matched_run()
    normal=matched_run(False)
    assert all(v['did']=='0' for a in normal['arms'].values() for v in a.values())
    print(json.dumps({'status':'STATECRAFT_COUNTERFACTUAL_OK','shock':actual,'normal':normal},indent=2))
if __name__=='__main__':main()
