"""Matched fictional associations: consent, capacity, quorum and petition delivery."""
import json
from qualify_roots import Checks
from qualify_political_economy_reference import run

def main():
    c=Checks()
    scenarios=[('mobilized',True,True,2),('abstention',True,False,2),('capacity',True,True,1),('normal',False,True,2)]
    data={}; total=0
    for name,shock,consent,capacity in scenarios:
        _,checks,opinions,result=run(shock,'1.00',name=='mobilized',True,dict(consent=consent,capacity=capacity))
        total+=len(checks);data[name]=dict(opinions=opinions,**result)
    m=data['mobilized'];a=data['abstention'];b=data['capacity'];n=data['normal']
    c.ok('same dissatisfaction independent of consent and capacity',m['opinions']==a['opinions']==b['opinions'])
    c.ok('two expressed supporters adopt one petition',m['reviews'][0]==(22,2,2,'ACCEPTED') and m['petitions']==[('EXPIRED',)] and m['deliveries']==1)
    c.ok('open petition prevents repeated demands',all(x[3]=='EXISTING_DEMAND' for x in m['reviews'][1:]))
    c.ok('abstention prevents quorum',all(x[2]<=1 and x[3]=='QUORUM' for x in a['reviews']) and not a['petitions'] and a['deliveries']==0)
    c.ok('organizational capacity independent of support',all(x[2]==2 and x[3]=='CAPACITY' for x in b['reviews']) and not b['petitions'])
    c.ok('normal outcomes no petition',not n['petitions'] and n['deliveries']==0)
    print(json.dumps({'status':'R03_COLLECTIVE_REFERENCE_ONLY','checks':total+len(c.items),'results':c.items,'scenarios':data},indent=2))
if __name__=='__main__':main()
