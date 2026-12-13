"""Existing investment and economic runtime with sovereign credit and debt service."""
from dataclasses import asdict
import json
from qualify_roots import Checks
from qualify_simulation import lift
from qualify_multisector_reference import seed,cash,runtime
from qualify_economic_reference import balance,entry
from multisector_reference import Policy
from investment_reference import Project,install as investment,recipes_at
from debt_reference import Loan,install
from runtime_reference import tx,Envelope

def snapshot(db):
    return {t:sorted(db.execute(f'SELECT * FROM "{t}"').fetchall(),key=repr) for t in
      ('credit_contract','public_debt','settlement_instruction','financial_obligation','obligation_source','payment_allocation',
       'journal_entry','posting','command_receipt','scheduled_event','commitment')}

def main():
    db=seed(); c=Checks()
    try:
        lift(db,'public_debt','credit_contract','public_asset','procurement_contract')
        with tx(db):
            db.execute("INSERT INTO bill VALUES('w','investment-bill','1','ADOPTED',1)")
            db.execute("INSERT INTO enacted_act VALUES('w','investment-act','1',2,3,'EFFECTIVE','investment-bill','1')")
            db.execute("INSERT INTO appropriation VALUES('w','investment','60.00','TEST',0,NULL,'investment-act','1')")
            db.execute("INSERT INTO public_service VALUES('w','irrigation','LOCAL_WATER_SERVICE','litre_per_tick')")
            entry(db,'opening-expense',[('treasury','CREDIT',9500),('external','DEBIT',9500)])
        k=runtime(recipes_at); investment(k,[Project('irrigate',4000,10,'transport',22)])
        install(k,[Loan('loan',6000,1000,25,28),Loan('excess',16000,1000,25,28)])
        def put(id,realm,kind,tick,payload):
            with tx(db): k.enqueue(db,Envelope('w',id,id,realm,kind,'1',tick,'OWNER_EXECUTION',0,None,payload))
        def l(id,realm,kind,tick,x='loan',n=None):
            put(id,realm,kind,tick,dict(loan=x,**({} if n is None else {'number':n})))
        def p(id,realm,kind,tick):
            put(id,realm,kind,tick,{'project':'irrigate'})
        l('request','PF','RequestLoan',20)
        l('request-excess','PF','RequestLoan',20,'excess')
        l('early-draw','BM','DrawLoan',20)
        p('project','IP','ProposeProject',20)
        p('reserve','PF','AuthorizeProject',21)
        l('approve','BM','ApproveLoan',21)
        l('approve-excess','BM','ApproveLoan',21,'excess')
        p('verify','IP','VerifyProject',22)
        p('unfunded-pay','PF','PayProject',22)
        l('draw','BM','DrawLoan',23)
        p('funded-pay','PF','PayProject',23)
        p('commission','IP','CommissionProject',24)
        l('arrears','PF','RepayLoan',25,n=1)
        put('period','MM','SettleNetworkPeriod',26,asdict(Policy()))
        l('retry','PF','RepayLoan',27,n=1)
        l('last','PF','RepayLoan',28,n=2)
        opening=cash(db)
        def advance(t,phase='OWNER_EXECUTION'): k.advance(db,'w',t,phase)
        def run(id,expected='APPLIED'): c.ok(id,k.dispatch(db,'w',id)==expected)
        advance(20)
        run('request'); run('request-excess'); run('early-draw','REJECTED'); run('project')
        c.ok('requests do not create cash or debt',cash(db)==opening and db.execute("SELECT count(*) FROM public_debt").fetchone()==(0,))
        advance(21); run('reserve'); run('approve'); run('approve-excess','REJECTED')
        c.ok('approval not draw',cash(db)==opening)
        advance(22); run('verify'); run('unfunded-pay','REJECTED')
        advance(23); before=snapshot(db)
        c.reject('interrupted draw',lambda:k.dispatch(db,'w','draw',True),(RuntimeError,))
        c.ok('draw rollback atomic',snapshot(db)==before)
        run('draw')
        c.ok('actual cash and matching debt',balance(db,'treasury')==6500 and balance(db,'bank-loan-asset')==6000 and balance(db,'public-debt-liability')==-6000)
        c.ok('draw replay',k.dispatch(db,'w','draw')=='REPLAY')
        run('funded-pay')
        c.ok('loan enables project payment',balance(db,'treasury')==2500)
        advance(24); run('commission')
        advance(25,'DUE_AUTHORITY'); run('due-loan-1')
        c.ok('due principal and interest',db.execute("SELECT amount FROM financial_obligation WHERE obligation_id LIKE 'debt-loan-1-%' ORDER BY obligation_id").fetchall()==[('6.00',),('30.00',)])
        advance(25); run('arrears','REJECTED')
        c.ok('unpaid due remains open and debt unchanged',db.execute("SELECT count(*) FROM financial_obligation WHERE obligation_id LIKE 'debt-loan-1-%' AND status='OPEN'").fetchone()==(2,) and balance(db,'public-debt-liability')==-6000)
        advance(26); run('period')
        c.ok('economic tax revenue replenishes treasury',balance(db,'treasury')>=3600)
        advance(27); before=snapshot(db)
        c.reject('interrupted repayment',lambda:k.dispatch(db,'w','retry',True),(RuntimeError,))
        c.ok('repayment rollback',snapshot(db)==before)
        run('retry')
        c.ok('principal reduced but interest is not principal',balance(db,'bank-loan-asset')==3000 and balance(db,'public-debt-liability')==-3000)
        advance(28,'DUE_AUTHORITY'); run('due-loan-2')
        # No invented cash: remaining liquidity is insufficient after first installment.
        advance(28); run('last','REJECTED')
        c.ok('second unpaid installment remains due',db.execute("SELECT count(*) FROM financial_obligation WHERE obligation_id LIKE 'debt-loan-2-%' AND status='OPEN'").fetchone()==(2,))
        c.ok('cash conservation and paired debt',sum(cash(db).values())==sum(opening.values()) and balance(db,'bank-loan-asset')==-balance(db,'public-debt-liability'))
        c.ok('no FK violations',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'status':'FUNDED_DEBT_REFERENCE_ONLY','checks':len(c.items),'results':c.items,'remaining_principal_minor':3000},indent=2))
    finally: db.close()
if __name__=='__main__': main()
