"""R03 one-period fuel economy reference. Pure deterministic plan, integer minor units.
Not calibrated, no national law, not a full SFC balance sheet or production runtime.
Cash is conserved across five sectors; funded credit creates matched financial claims.
"""
from dataclasses import dataclass, asdict
from itertools import product

SECTORS=('household','firm','treasury','bank','external')
CURRENCY='TEST'
VERSION='fuel-sfc-reference-1'

def require(ok,message):
    if not ok: raise ValueError(message)

def ceildiv(a,b):
    return (a+b-1)//b

@dataclass(frozen=True)
class Parameters:
    capacity:int=100
    loss:int=40
    demand:int=100
    import_limit:int=40
    base_price:int=100
    import_price:int=160
    wage_per_unit:int=20
    subsidy_per_import:int=30
    elasticity_bps:int=5000
    turnover_tax_bps:int=1000
    controlled:bool=False
    opening_stock:int=0
    loan_request:int=0
    loan_approved_limit:int=0
    bank_reserve:int=5000
    grant_request:int=0
    grant_approved_limit:int=0

@dataclass(frozen=True)
class Flow:
    id:str
    payer:str
    payee:str
    amount:int
    kind:str

def validate(p,opening):
    for k,v in asdict(p).items():
        if k=='controlled': require(type(v) is bool,'controlled must be boolean')
        else: require(type(v) is int and 0<=v<=10**9,'invalid integer '+k)
    require(p.capacity>0 and p.base_price>0 and p.import_price>=p.base_price,'invalid capacity/price')
    require(p.loss<=p.capacity and p.elasticity_bps<=10000 and p.turnover_tax_bps<=10000,'invalid ratio')
    require(p.subsidy_per_import<=p.import_price-p.base_price,'subsidy above import premium')
    require(set(opening)==set(SECTORS) and all(type(v) is int and 0<=v<=10**12 for v in opening.values()),'invalid opening cash')

def simulate(p,opening):
    validate(p,opening)
    cash=dict(opening); flows=[]
    def pay(id,payer,payee,amount,kind):
        require(type(amount) is int and 0<=amount<=cash[payer],'unfunded flow '+id)
        if amount:
            cash[payer]-=amount; cash[payee]+=amount
            flows.append(Flow(id,payer,payee,amount,kind))
    # Approval is not cash; actual draw is constrained by lender cash/reserve.
    loan=min(p.loan_request,p.loan_approved_limit,max(0,cash['bank']-p.bank_reserve))
    pay('loan','bank','treasury',loan,'FUNDED_LOAN')
    grant=min(p.grant_request,p.grant_approved_limit,cash['external'])
    pay('grant','external','treasury',grant,'GRANT')
    # Production is bounded both by physical capacity and wage affordability.
    produced=p.capacity-p.loss
    if p.wage_per_unit: produced=min(produced,cash['firm']//p.wage_per_unit)
    wage=produced*p.wage_per_unit
    pay('wage','firm','household',wage,'WAGE')
    need=max(0,p.demand-p.opening_stock-produced)
    imported=min(need,p.import_limit,cash['firm']//p.import_price)
    pay('import','firm','external',imported*p.import_price,'IMPORT')
    subsidy=min(imported*p.subsidy_per_import,cash['treasury'])
    pay('subsidy','treasury','firm',subsidy,'SUBSIDY')
    available=p.opening_stock+produced+imported
    premium=imported*(p.import_price-p.base_price)-subsidy
    # Controlled price is an explicitly selected authorized regime in the fixture.
    price=p.base_price if p.controlled else p.base_price+ceildiv(premium,max(1,available))
    demand=max(0,p.demand-ceildiv(p.demand*p.elasticity_bps*(price-p.base_price),10000*p.base_price))
    affordable=min(demand,cash['household']//price)
    delivered=min(available,affordable)
    sales=delivered*price
    pay('sale','household','firm',sales,'FUEL_SALE')
    assessed=sales*p.turnover_tax_bps//10000
    collected=min(assessed,cash['firm'])
    pay('tax','firm','treasury',collected,'TAX')
    stock=available-delivered
    require(p.opening_stock+produced+imported==delivered+stock,'physical imbalance')
    require(sum(cash.values())==sum(opening.values()) and min(cash.values())>=0,'cash imbalance')
    return {'version':VERSION,'parameters':asdict(p),'opening_cash':dict(opening),'closing_cash':cash,
            'flows':[asdict(f) for f in flows],
            'physical':{'produced':produced,'imported':imported,'available':available,'delivered':delivered,
                        'closing_stock':stock,'price_adjusted_demand':demand,'affordable_demand':affordable,
                        'physical_shortage':max(0,demand-available),'unmet_demand':demand-delivered},
            'price':price,'wages':wage,'sales':sales,'subsidy':subsidy,'tax_assessed':assessed,'tax_collected':collected,
            'loan_drawn':loan,'grant_received':grant,'bank_loan_asset_delta':loan,'public_debt_delta':loan,
            'fiscal_cash_before_financing':cash['treasury']-loan-grant,
            'fiscal_net_flow_excluding_loans':cash['treasury']-opening['treasury']-loan}

DEFAULT_OPENING={'household':20000,'firm':20000,'treasury':10000,'bank':20000,'external':20000}

def sensitivity():
    return [simulate(Parameters(loss=loss,import_limit=imports,subsidy_per_import=subsidy),DEFAULT_OPENING)
            for loss,imports,subsidy in product((0,40,80),(0,40,80),(0,30,60))]
