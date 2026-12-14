"""Matched negotiated reporting commitments: full, counteroffer, refusal, breach."""
import json
from qualify_roots import Checks
from qualify_political_economy_reference import run

def main():
    c=Checks(); result={}; total=0
    for name,kind,accept,deliver in [('full','FULL',True,True),('counter','COUNTER',True,True),
        ('declined','COUNTER',False,True),('refused','REFUSE',False,False),('breach','FULL',True,False)]:
        _,checks,opinions,state=run(True,'1.00',name=='full',True,dict(consent=True,capacity=2),dict(kind=kind,accept=accept,deliver=deliver))
        result[name]=state; total+=len(checks)
    for name in ('full','counter'):
        x=result[name]
        c.ok(name+' verified, task and case closed',x['dialogue'][0][1]=='FULFILLED' and x['tasks']==[('DONE',)] and x['outcomes']==[('VERIFIED',)] and x['cases']==[('CLOSED',)] and x['petitions']==[('RESOLVED',)])
    c.ok('counteroffer narrower than full',set(result['full']['reports'][0])-set(result['counter']['reports'][0])=={'unmet'})
    for name,status in [('declined','DECLINED'),('refused','REFUSED')]:
        x=result[name]
        c.ok(name+' no false commitment or resolution',x['dialogue'][0][1]==status and not x['tasks'] and not x['reports'] and x['cases']==[('OPEN',)] and x['petitions']==[('EXPIRED',)])
    x=result['breach']
    c.ok('missed deadline never treated as success',x['dialogue']==[('FULL','BREACHED')] and x['tasks']==[('EXPIRED',)] and x['outcomes']==[('REJECTED',)] and x['cases']==[('OPEN',)] and not x['reports'])
    print(json.dumps({'status':'R03_DIALOGUE_REFERENCE_ONLY','checks':total+len(c.items),'results':c.items,'scenarios':result},indent=2))
if __name__=='__main__':main()
