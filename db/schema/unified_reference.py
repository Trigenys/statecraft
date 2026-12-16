"""R03 consolidated period: upstream supply -> competitive food market -> next tick.
One composite transaction and one unique period per world. Research only.
"""
from dataclasses import asdict,replace
import json
from runtime_reference import Registry,Kernel,Envelope,Rejected,require,canonical
from multisector_reference import RECIPES,Policy,step
from qualify_multisector_reference import persist_result
from qualify_economic_reference import balance
from enterprise_lifecycle_reference import install as enterprises
from labor_reference import install as labor,allocations,payroll,indicators

DDL="""
CREATE TABLE r03_unified_period(
 world_id TEXT NOT NULL, tick INTEGER NOT NULL, command_id TEXT NOT NULL, evidence TEXT NOT NULL,
 PRIMARY KEY(world_id,tick), UNIQUE(world_id,command_id),
 FOREIGN KEY(world_id,command_id) REFERENCES command_receipt(world_id,command_id),
 CHECK(json_valid(evidence))
) STRICT;
"""
UPSTREAM=tuple(r for r in RECIPES if r.sector!='agriculture')
OWNERS={'firm':'fuel-firm','transport':'transport'}
NONCASH={'opening-offset','bank-loan-asset','public-debt-liability'}

def cash_total(db):
    accounts=[a for a, in db.execute("SELECT account_id FROM account WHERE world_id='w'") if a not in NONCASH]
    balances=[balance(db,a) for a in accounts]
    require(min(balances,default=0)>=0,'negative cash')
    return sum(balances)

def install(startups,vacancies,preferences,policies,demand,kernel=None,policy_provider=None,period_hook=None):
    # External shock scenario pinned in trusted configuration; not autonomous policy choice.
    require(policies and all(isinstance(p,Policy) for p in policies),'missing policies')
    require(type(demand) is int and 0<=demand<=10**6,'bad food demand')
    k=Kernel(Registry()) if kernel is None else kernel
    market=enterprises(k,startups,allocations,payroll,register_market=False)
    labor(k,vacancies,preferences)
    def validate(p): return set(p)=={'index'} and type(p['index']) is int and 0<=p['index']<len(policies)
    def handle(db,e,k):
        require(e.world=='w','fixture world only')
        index=e.payload['index']
        require(e.tick==21+index and e.phase=='OWNER_EXECUTION','period clock mismatch')
        if db.execute("SELECT 1 FROM r03_unified_period WHERE world_id='w' AND tick=?",(e.tick,)).fetchone():
            raise Rejected('PERIOD_ALREADY_SETTLED')
        require(index==db.execute("SELECT count(*) FROM r03_unified_period WHERE world_id='w'").fetchone()[0],'period gap')
        opening=cash_total(db)
        upstream_cash={s:balance(db,s) for s in ('firm','transport','household','treasury','bank','external')}
        upstream_stock={s:int(db.execute("SELECT quantity FROM inventory WHERE world_id='w' AND enterprise_id=? AND item_id=?",(owner,s)).fetchone()[0]) for s,owner in OWNERS.items()}
        p=policies[index]
        if policy_provider is not None: p=policy_provider(db,e,p)
        # Upstream sells some transport to households. The remaining trips feed the competitive market.
        result=step(UPSTREAM,p,upstream_cash,upstream_stock)
        persist_result(db,replace(e,command=e.command+'-up'),result,OWNERS)
        down=market(db,replace(e,command=e.command+'-food',payload={'demand':demand,'input_price':result['prices']['transport'],'tax_bps':p.tax_bps}),k)
        require(cash_total(db)==opening,'cross-sector cash mismatch')
        require(result['closing_stock']['transport']-down['input_stock']==sum(down['output'].values()),'cross-sector physical mismatch')
        evidence=dict(upstream_price=result['prices'],upstream_output=result['outputs'],transport_available=result['closing_stock']['transport'],
          transport_remaining=down['input_stock'],food_price=down['prices'],food_output=down['output'],food_sold=down['sold'],unmet=down['unmet'],
          labor=indicators(db,e.tick),cash_total=opening,subsidy=result['subsidy'],fuel_imports=result['imports']['firm'])
        db.execute("INSERT INTO r03_unified_period VALUES('w',?,?,?)",(e.tick,e.command,canonical(evidence)))
        if period_hook is not None: period_hook(db,e,k,evidence)
        if index+1<len(policies):
            id='unified-'+str(index+1)
            k.enqueue(db,Envelope('w',id,id,'MM','SettleUnifiedPeriod','1',e.tick+1,'OWNER_EXECUTION',0,None,{'index':index+1}))
    k.registry.register('MM','SettleUnifiedPeriod','1',validate,handle)
    return k
