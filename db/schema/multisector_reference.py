"""R03 recipe network, deterministic integer quantities and minor currency units."""
from dataclasses import dataclass,asdict
from economic_reference import Flow,ceildiv,require

@dataclass(frozen=True)
class Recipe:
    sector:str
    capacity:int
    wage:int
    markup:int
    inputs:tuple
    household_demand:int

RECIPES=(Recipe('firm',100,20,80,(),20),Recipe('transport',30,20,30,(('firm',1),),10),
         Recipe('agriculture',20,20,30,(('transport',1),),20))
CASH={'household':20000,'firm':20000,'transport':20000,'agriculture':20000,
      'treasury':10000,'bank':20000,'external':20000}

@dataclass(frozen=True)
class Policy:
    fuel_loss:int=0
    import_limit:int=40
    import_price:int=160
    subsidy_per_import:int=0
    tax_bps:int=1000
    controlled_fuel:bool=False

def ordered(recipes):
    specs={r.sector:r for r in recipes}
    require(len(specs)==len(recipes) and 'firm' in specs,'duplicate or missing energy sector')
    require(not set(specs)&{'household','treasury','bank','external'},'reserved sector')
    for r in recipes:
        require(type(r.sector) is str and r.sector and all(type(v) is int and 0<=v<=10**6 for v in
          (r.capacity,r.wage,r.markup,r.household_demand)) and r.capacity>0 and r.wage+r.markup>0,'invalid recipe')
        require(len({x[0] for x in r.inputs})==len(r.inputs),'duplicate input')
        require(all(s in specs and type(q) is int and 0<q<=1000 for s,q in r.inputs),'invalid input')
    require(not specs['firm'].inputs,'fuel source must be exogenous')
    done=[]
    while len(done)<len(specs):
        ready=sorted(s for s,r in specs.items() if s not in done and all(i in done for i,_ in r.inputs))
        require(ready,'cyclic production recipes not supported')
        done.extend(ready)
    return [specs[s] for s in done]

def step(recipes,policy,cash,stock,tax_rates=None):
    rs=ordered(recipes); sectors=tuple(r.sector for r in rs); fuel=next(r for r in rs if r.sector=='firm')
    require(set(stock)==set(sectors) and set(cash)==set(sectors)|{'household','treasury','bank','external'},'scope mismatch')
    require(all(type(v) is int and 0<=v<=10**12 for v in (*cash.values(),*stock.values())),'invalid opening stock/cash')
    require(all(type(v) is int and 0<=v<=10**9 for k,v in asdict(policy).items() if k!='controlled_fuel')
            and type(policy.controlled_fuel) is bool,'invalid policy')
    base=fuel.wage+fuel.markup
    require(policy.fuel_loss<=fuel.capacity and policy.tax_bps<=10000 and policy.import_price>=base
            and policy.subsidy_per_import<=policy.import_price-base,'invalid policy bounds')
    opening_cash=dict(cash); opening_stock=dict(stock); cash=dict(cash); stock=dict(stock)
    flows=[]; prices={}; outputs={s:0 for s in sectors}; inputs={s:{} for s in sectors}
    imports={s:0 for s in sectors}; final={s:0 for s in sectors}; turnover={s:0 for s in sectors}; subsidy=0
    def pay(payer,payee,value,kind):
        require(type(value) is int and 0<=value<=cash[payer] and payer!=payee,'unfunded flow')
        if value:
            cash[payer]-=value; cash[payee]+=value
            flows.append(asdict(Flow(str(len(flows)+1),payer,payee,value,kind)))
    def purchase(buyer,seller,q,kind):
        require(0<=q<=stock[seller],'inventory shortage')
        value=q*prices[seller]
        pay(buyer,seller,value,kind)
        stock[seller]-=q; turnover[seller]+=value
    for r in rs:
        s=r.sector
        qty=r.capacity-policy.fuel_loss if s=='firm' else r.capacity
        cost=r.wage+sum(prices[i]*q for i,q in r.inputs)
        if cost: qty=min(qty,cash[s]//cost)
        for i,q in r.inputs: qty=min(qty,stock[i]//q)
        for i,q in r.inputs:
            consumed=qty*q; purchase(s,i,consumed,'INTERMEDIATE'); inputs[s][i]=consumed
        pay(s,'household',qty*r.wage,'WAGE')
        outputs[s]=qty; stock[s]+=qty
        prices[s]=cost+r.markup
        if s=='firm':
            target=r.household_demand+sum(t.capacity*q for t in rs for i,q in t.inputs if i==s)
            imp=min(max(0,target-stock[s]),policy.import_limit,cash[s]//policy.import_price)
            pay(s,'external',imp*policy.import_price,'IMPORT'); stock[s]+=imp; imports[s]=imp
            subsidy=min(imp*policy.subsidy_per_import,cash['treasury'])
            pay('treasury',s,subsidy,'SUBSIDY')
            prices[s]=base if policy.controlled_fuel else base+ceildiv(imp*(policy.import_price-base)-subsidy,max(1,stock[s]))
    for r in sorted(rs,key=lambda r:(r.sector!='agriculture',r.sector)):
        s=r.sector; qty=min(r.household_demand,stock[s],cash['household']//prices[s])
        purchase('household',s,qty,'FINAL_SALE'); final[s]=qty
    tax_rates={} if tax_rates is None else dict(tax_rates)
    require(set(tax_rates)<=set(sectors) and all(type(v) is int and 0<=v<=policy.tax_bps for v in tax_rates.values()),'invalid targeted tax rate')
    assessed={s:turnover[s]*tax_rates.get(s,policy.tax_bps)//10000 for s in sorted(sectors)}
    collected={}
    for s,value in assessed.items():
        collected[s]=min(value,cash[s]); pay(s,'treasury',collected[s],'TAX')
    for s in sectors:
        require(opening_stock[s]+outputs[s]+imports[s]==stock[s]+final[s]+sum(x.get(s,0) for x in inputs.values()),'physical imbalance')
    require(sum(opening_cash.values())==sum(cash.values()) and min(cash.values())>=0,'cash imbalance')
    return {'version':'recipe-network-1','policy':asdict(policy),'opening_cash':opening_cash,'closing_cash':cash,
            'opening_stock':opening_stock,'closing_stock':stock,'outputs':outputs,'inputs':inputs,'imports':imports,
            'prices':prices,'final_sales':final,'turnover':turnover,'tax_assessed':assessed,'tax_collected':collected,
            'subsidy':subsidy,'flows':flows}

def trajectory(recipes,policies,cash=None,stock=None):
    cash=dict(CASH if cash is None else cash)
    stock={r.sector:0 for r in recipes} if stock is None else dict(stock)
    history=[]
    for p in policies:
        result=step(recipes,p,cash,stock); history.append(result)
        cash=result['closing_cash']; stock=result['closing_stock']
    return history
