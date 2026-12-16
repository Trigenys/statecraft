"""R03 competitive final-good market, reference only. Integer physical and cash flows."""
from dataclasses import dataclass,asdict
from economic_reference import require,Flow

@dataclass(frozen=True)
class Firm:
    id:str
    capacity:int
    wage:int
    markup:int
    idle:int=0
    active:bool=True

def clear(firms,cash,stocks,input_stock,demand,input_price,tax_bps=1000,labor=None):
    fs=sorted(firms,key=lambda f:f.id)
    ids={f.id for f in fs}
    require(len(ids)==len(fs) and not ids&{'household','transport','treasury','external'},'invalid firm identities')
    labor_accounts=set()
    if labor is not None:
        require(set(labor)==ids,'labor scope mismatch')
        assignments=[(account,units) for jobs in labor.values() for account,units in jobs]
        require(len({account for account,_ in assignments})==len(assignments) and all(type(account) is str and account and account not in ids|{'transport','treasury','external'} and type(units) is int and units>0 for account,units in assignments),'invalid or duplicate worker')
        labor_accounts={account for account,_ in assignments}
    require(set(stocks)==ids and set(cash)==ids|{'household','transport','treasury','external'}|labor_accounts,'scope mismatch')
    require(all(type(v) is int and 0<=v<=10**12 for v in (*cash.values(),*stocks.values(),input_stock,demand,input_price,tax_bps))
            and input_price>0 and tax_bps<=10000,'invalid inputs')
    for f in fs:
        require(type(f.id) is str and f.id and all(type(v) is int and 0<=v<=10**6 for v in (f.capacity,f.wage,f.markup,f.idle))
                and f.capacity>0 and type(f.active) is bool,'invalid firm')
    cash=dict(cash); stocks=dict(stocks); opening=dict(cash); initial=dict(stocks); upstream=input_stock
    flows=[]; output={f.id:0 for f in fs}; sold=dict(output); tax=dict(output); prices={f.id:input_price+f.wage+f.markup for f in fs}
    def pay(a,b,value,kind):
        require(0<=value<=cash[a],'insufficient cash')
        if value:
            cash[a]-=value; cash[b]+=value
            flows.append(asdict(Flow(str(len(flows)+1),a,b,value,kind)))
    # Merit order allocates scarce inputs and final demand by price, stable ID ties.
    ranked=sorted((f for f in fs if f.active),key=lambda f:(prices[f.id],f.id))
    planned_demand=demand
    for f in ranked:
        # Planned demand is not a guaranteed sale. Avoid producing more than market demand.
        target=max(0,planned_demand-stocks[f.id])
        q=min(f.capacity,target,input_stock,cash[f.id]//(input_price+f.wage))
        if labor is not None: q=min(q,sum(units for _,units in labor[f.id]))
        pay(f.id,'transport',q*input_price,'INPUT')
        if labor is None:
            pay(f.id,'household',q*f.wage,'WAGE')
        else:
            remaining=q
            for account,units in labor[f.id]:
                worked=min(remaining,units)
                pay(f.id,account,worked*f.wage,'WAGE')
                remaining-=worked
            require(remaining==0,'work allocation mismatch')
        input_stock-=q; stocks[f.id]+=q; output[f.id]=q
        planned_demand=max(0,planned_demand-stocks[f.id])
    remaining=demand
    for f in ranked:
        q=min(remaining,stocks[f.id],cash['household']//prices[f.id])
        pay('household',f.id,q*prices[f.id],'SALE')
        sold[f.id]=q; stocks[f.id]-=q; remaining-=q
        tax[f.id]=q*prices[f.id]*tax_bps//10000
        pay(f.id,'treasury',tax[f.id],'TAX')
    idle={f.id:(f.idle+1 if f.active and not output[f.id] and not sold[f.id] else 0 if f.active else f.idle) for f in fs}
    suspended=[f.id for f in fs if f.active and idle[f.id]>=2]
    require(sum(opening.values())==sum(cash.values()) and min(cash.values())>=0,'cash conservation')
    require(upstream-input_stock==sum(output.values()),'input conservation')
    require(all(initial[i]+output[i]==stocks[i]+sold[i] for i in ids),'output conservation')
    return dict(cash=cash,stocks=stocks,input_stock=input_stock,prices=prices,output=output,sold=sold,tax=tax,
                unmet=remaining,idle=idle,suspended=suspended,flows=flows)
