from qualify_political_economy_reference import run
from govsim_endogenous_reference import chart,OPEN,ASSESS
def main():
    c=chart()
    opened=c.step(c.initial(),OPEN,100)
    for severity,expected in [(0,'closed.recovered'),(39,'closed.recovered'),(40,'active.unconfirmed'),(79,'active.unconfirmed'),(80,'active.escalated'),(100,'active.escalated')]:
        assert c.step(opened,ASSESS,severity)['crisis']==expected
    for shock,budget,fault in [(True,'12.00',True),(True,'1.00',False),(False,'12.00',False)]:
        periods,checks=run(shock,budget,fault,crises=True)
        baseline,_=run(shock,budget,fault)
        assert periods==baseline
        assert checks
    print('STATECRAFT_GOVSIM_ENDOGENOUS_OK')
if __name__=='__main__':main()
