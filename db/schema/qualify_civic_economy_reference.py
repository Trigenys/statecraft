"""Matched political-economy runs with individual observed public outcomes."""
import json
from qualify_roots import Checks
from qualify_political_economy_reference import run
from civic_economy_reference import response

def main():
    c=Checks()
    aided,a,ra=run(True,'12.00',True,True)
    unaided,b,rb=run(True,'1.00',False,True)
    normal,n,rn=run(False,'12.00',False,True)
    c.ok('same observations before public intervention',ra[:4]==rb[:4])
    c.ok('observed subsidized price lower',aided[2]['upstream_price']['firm']<unaided[2]['upstream_price']['firm'])
    c.ok('response after intervention differs',ra[4:]!=rb[4:])
    c.ok('normal world less stress than shock',rn[0][2]<rb[0][2])
    c.ok('bounded stress and trust',all(0<=v<=100 for rows in (ra,rb,rn) for row in rows for v in row[2:]))
    c.ok('neutral outcome recovers stress',response(50,50,80,50,dict(fuel_price=100,unmet=0,subsidy=0),None)==(47,50))
    print(json.dumps({'status':'R03_CIVIC_APPRAISAL_REFERENCE_ONLY','checks':len(a)+len(b)+len(n)+len(c.items),'results':a+b+n+c.items,
        'aided':ra,'unaided':rb,'normal':rn},indent=2))
if __name__=='__main__':main()
