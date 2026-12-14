"""Same fictional economy, opposite verified commitments, different electoral outcome."""
import json
from qualify_roots import Checks
from qualify_political_economy_reference import run

def main():
    c=Checks()
    good,a,opinions,x=run(True,'1.00',True,True,dict(consent=True,capacity=2),dict(kind='FULL',accept=True,deliver=True),True)
    bad,b,other,y=run(True,'1.00',False,True,dict(consent=True,capacity=2),dict(kind='FULL',accept=True,deliver=False),True)
    c.ok('matched economic and institutional trust trajectory',good==bad and opinions==other)
    c.ok('observed fulfillment increases personal credibility',x['credibility']==[('a',60),('b',60),('outsider',50)] and x['revisions']==2)
    c.ok('observed breach reduces personal credibility',y['credibility']==[('a',40),('b',40),('outsider',50)] and y['revisions']==2)
    c.ok('one abstention and two actual ballots each',x['turnout']==y['turnout']==2)
    c.ok('certified plurality after fulfillment',x['election']=='CERTIFIED' and x['votes']==[('challenger','0',0),('incumbent','2',1)])
    c.ok('certified plurality after breach',y['election']=='CERTIFIED' and y['votes']==[('challenger','2',1),('incumbent','0',0)])
    print(json.dumps({'status':'R03_ELECTORAL_MEMORY_REFERENCE_ONLY','checks':len(a)+len(b)+len(c.items),'results':c.items,'fulfilled':x,'breached':y},indent=2))
if __name__=='__main__':main()
