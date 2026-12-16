"""Bounded funded sovereign lending reference. No money creation or national law."""
from dataclasses import dataclass,asdict
import json
from qualify_economic_reference import entry,balance,amount
from qualify_transactions import cents
from runtime_reference import require,Rejected,Envelope,canonical

@dataclass(frozen=True)
class Loan:
    id:str
    principal:int
    rate_bps:int
    first_due:int
    second_due:int

def deny(ok,reason):
    if not ok: raise Rejected(reason)

def install(kernel,loans,approval_limit=8000,reserve=5000):
    specs={x.id:x for x in loans}
    require(len(specs)==len(loans) and type(approval_limit) is int and approval_limit>0 and type(reserve) is int and reserve>=0,'invalid lender policy')
    for x in loans:
        require(type(x.id) is str and x.id and all(type(v) is int for v in (x.principal,x.rate_bps,x.first_due,x.second_due))
                and 2<=x.principal<=10**9 and 0<=x.rate_bps<=10000 and 0<x.first_due<x.second_due,'invalid terms')
    def terms(x):
        return canonical(dict(version='1',borrower='c',lender='lender',currency='TEST',**asdict(x)))
    def loan(e):
        deny(e.world=='w','FIXTURE_WORLD_ONLY')
        return specs[e.payload['loan']]
    def valid(p):
        return set(p)=={'loan'} and type(p['loan']) is str and p['loan'] in specs
    def installment(p):
        return set(p)=={'loan','number'} and valid({'loan':p['loan']}) and type(p['number']) is int and p['number'] in (1,2)
    def credit(db,x):
        return db.execute("SELECT status,terms_ref,currency,bank_114_bank_id FROM credit_contract WHERE world_id='w' AND credit_id=?",(x.id,)).fetchone()
    def debt(db,x):
        row=db.execute("SELECT principal,terms_ref,currency FROM public_debt WHERE world_id='w' AND debt_id=?",(x.id,)).fetchone()
        deny(row and row[1:]==(terms(x),'TEST'),'NO_MATCHING_DEBT')
        return cents(row[0]) if row[0]!='0.00' else 0
    def request(db,e,k):
        x=loan(e); deny(credit(db,x) is None,'CREDIT_EXISTS')
        db.execute("INSERT INTO credit_contract VALUES('w',?,?,'TEST_REQUESTED','TEST','lender')",(x.id,terms(x)))
    def approve(db,e,k):
        x=loan(e); deny(credit(db,x)==('TEST_REQUESTED',terms(x),'TEST','lender'),'NOT_REQUESTED')
        deny(db.execute("SELECT 1 FROM bank WHERE world_id='w' AND bank_id='lender' AND status='TEST_ACTIVE'").fetchone(),'LENDER_UNAVAILABLE')
        approved=0
        for other in specs.values():
            status=credit(db,other)
            if status and status[0]=='TEST_APPROVED': approved+=other.principal
            if status and status[0]=='TEST_DRAWN': approved+=debt(db,other)
        deny(approved+x.principal<=approval_limit,'CREDIT_EXPOSURE_LIMIT')
        deny(balance(db,'bank')-reserve>=x.principal,'BANK_LIQUIDITY')
        deny(e.tick<x.first_due,'TERMS_EXPIRED')
        db.execute("UPDATE credit_contract SET status='TEST_APPROVED' WHERE world_id='w' AND credit_id=?",(x.id,))
    def draw(db,e,k):
        x=loan(e); deny(credit(db,x)==('TEST_APPROVED',terms(x),'TEST','lender'),'NOT_APPROVED')
        deny(e.tick<x.first_due,'TERMS_EXPIRED')
        deny(db.execute("SELECT 1 FROM bank WHERE world_id='w' AND bank_id='lender' AND status='TEST_ACTIVE'").fetchone(),'LENDER_UNAVAILABLE')
        deny(balance(db,'bank')-reserve>=x.principal,'BANK_LIQUIDITY')
        entry(db,e.command,[('bank','CREDIT',x.principal),('treasury','DEBIT',x.principal),
          ('bank-loan-asset','DEBIT',x.principal),('public-debt-liability','CREDIT',x.principal)],tick=e.tick)
        db.execute("INSERT INTO public_debt VALUES('w',?,?,'TEST',?)",(x.id,amount(x.principal),terms(x)))
        db.execute("INSERT INTO settlement_instruction VALUES('w',?,'APPLIED',?)",('draw-'+x.id,x.id))
        db.execute("UPDATE credit_contract SET status='TEST_DRAWN' WHERE world_id='w' AND credit_id=?",(x.id,))
        for n,tick in ((1,x.first_due),(2,x.second_due)):
            sid='due-'+x.id+'-'+str(n)
            k.enqueue(db,Envelope('w',sid,sid,'PF','AssessDebtService','1',tick,'DUE_AUTHORITY',0,None,{'loan':x.id,'number':n}))
    def obligation(x,n,kind):
        return 'debt-'+x.id+'-'+str(n)+'-'+kind
    def due_parts(x,n):
        first=x.principal//2
        principal=first if n==1 else x.principal-first
        # Fixed contractual schedule; no default interest, interest on scheduled opening principal.
        outstanding=x.principal if n==1 else x.principal-first
        return principal,outstanding*x.rate_bps//10000
    def assess(db,e,k):
        x=loan(e); n=e.payload['number']; due=x.first_due if n==1 else x.second_due
        deny(credit(db,x)==('TEST_DRAWN',terms(x),'TEST','lender') and e.tick==due,'NOT_DUE')
        principal,interest=due_parts(x,n)
        for kind,value in [('principal',principal),('interest',interest)]:
            if not value: continue
            oid=obligation(x,n,kind)
            deny(not db.execute("SELECT 1 FROM financial_obligation WHERE world_id='w' AND obligation_id=?",(oid,)).fetchone(),'ALREADY_ASSESSED')
            db.execute("INSERT INTO financial_obligation VALUES('w',?,?,'TEST',?,'OPEN',NULL)",(oid,amount(value),due))
            db.execute("INSERT INTO obligation_source VALUES('w',?,'primary','PUBLIC_DEBT','PRIMARY',NULL,?,NULL,NULL,NULL,NULL,NULL)",(oid,x.id))
    def repay(db,e,k):
        x=loan(e); n=e.payload['number']; due=x.first_due if n==1 else x.second_due
        deny(credit(db,x)==('TEST_DRAWN',terms(x),'TEST','lender') and e.tick>=due,'NOT_PAYABLE')
        if n==2:
            deny(not db.execute("SELECT 1 FROM financial_obligation WHERE world_id='w' AND obligation_id IN (?,?) AND status!='SETTLED'",(obligation(x,1,'principal'),obligation(x,1,'interest'))).fetchone(),'EARLIER_INSTALLMENT_UNPAID')
        principal,interest=due_parts(x,n)
        deny(debt(db,x)>=principal,'PRINCIPAL_EXCEEDED')
        deny(balance(db,'treasury')>=principal+interest,'TREASURY_LIQUIDITY')
        for kind,value in [('principal',principal),('interest',interest)]:
            if not value: continue
            oid=obligation(x,n,kind)
            row=db.execute("""SELECT o.amount,o.status,o.due_at FROM financial_obligation o JOIN obligation_source s
              ON s.world_id=o.world_id AND s.obligation_id=o.obligation_id WHERE o.world_id='w' AND o.obligation_id=?
              AND s.source_kind='PUBLIC_DEBT' AND s.source_role='PRIMARY' AND s.alt_public_debt_debt_id=?""",(oid,x.id)).fetchone()
            deny(row==(amount(value),'OPEN',due),'NO_OPEN_DEBT_OBLIGATION')
            jid=e.command+'-'+kind
            lines=[('treasury','CREDIT',value),('bank','DEBIT',value)]
            if kind=='principal': lines.extend([('bank-loan-asset','CREDIT',value),('public-debt-liability','DEBIT',value)])
            entry(db,jid,lines,tick=e.tick)
            db.execute("INSERT INTO payment_allocation VALUES('w',?,?,'TEST',?,?)",('alloc-'+oid,amount(value),oid,jid))
            db.execute("UPDATE financial_obligation SET status='SETTLED' WHERE world_id='w' AND obligation_id=?",(oid,))
        remaining=debt(db,x)-principal
        db.execute("UPDATE public_debt SET principal=? WHERE world_id='w' AND debt_id=?",(amount(remaining) if remaining else '0.00',x.id))
        if not remaining: db.execute("UPDATE credit_contract SET status='TEST_REPAID' WHERE world_id='w' AND credit_id=?",(x.id,))
    for realm,kind,validator,handler in [('PF','RequestLoan',valid,request),('BM','ApproveLoan',valid,approve),
      ('BM','DrawLoan',valid,draw),('PF','AssessDebtService',installment,assess),('PF','RepayLoan',installment,repay)]:
        kernel.registry.register(realm,kind,'1',validator,handler)
