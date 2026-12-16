"""Competitive market adapter. Research metadata only; existing PF/EE records hold cash and stock."""
from qualify_economic_reference import balance,entry,amount
from runtime_reference import require,Rejected
from enterprise_market_reference import Firm,clear
from dataclasses import dataclass

DDL="""
CREATE TABLE r03_firm_plan(
 world_id TEXT NOT NULL, enterprise_id TEXT NOT NULL, founder TEXT NOT NULL,
 capacity INTEGER NOT NULL CHECK(capacity>0), wage INTEGER NOT NULL CHECK(wage>=0),
 markup INTEGER NOT NULL CHECK(markup>=0), idle INTEGER NOT NULL CHECK(idle>=0),
 effective_at INTEGER NOT NULL, pending_capacity INTEGER NOT NULL DEFAULT 0 CHECK(pending_capacity>=0),
 pending_at INTEGER,
 PRIMARY KEY(world_id,enterprise_id),
 FOREIGN KEY(world_id,enterprise_id) REFERENCES enterprise(world_id,enterprise_id),
 FOREIGN KEY(world_id,founder) REFERENCES character(world_id,character_id),
 CHECK((pending_capacity=0 AND pending_at IS NULL) OR (pending_capacity>0 AND pending_at IS NOT NULL))
) STRICT;
"""
@dataclass(frozen=True)
class Startup:
    id:str
    capacity:int
    wage:int
    markup:int
    capital:int

def deny(ok,reason):
    if not ok: raise Rejected(reason)

def install(kernel,startups,labor_provider=None,payroll_hook=None,register_market=True):
    specs={x.id:x for x in startups}
    require(len(specs)==len(startups) and all(type(x.id) is str and x.id and x.id not in ('household','transport','treasury','external','firm','agriculture','bank')
      and all(type(v) is int and 0<=v<=10**6 for v in (x.capacity,x.wage,x.markup,x.capital)) and x.capacity>0 and x.capital>0 for x in startups),'invalid startup')
    def scope(e): deny(e.world=='w','FIXTURE_WORLD_ONLY')
    def valid(p): return set(p)=={'firm'} and type(p['firm']) is str and p['firm'] in specs
    def grow_valid(p):
        return set(p)=={'firm','extra'} and valid({'firm':p['firm']}) and type(p['extra']) is int and 0<p['extra']<=100
    def register(db,e,k):
        scope(e); x=specs[e.payload['firm']]
        deny(not db.execute("SELECT 1 FROM enterprise WHERE world_id='w' AND enterprise_id=?",(x.id,)).fetchone(),'FIRM_EXISTS')
        deny(balance(db,'household')>=x.capital,'FOUNDER_LIQUIDITY')
        db.execute("INSERT INTO enterprise VALUES('w',?,'TEST_AGRICULTURE','TEST_ACTIVE','p','1','t','c')",(x.id,))
        db.execute("INSERT INTO account_owner VALUES('w',?,'ENTERPRISE',NULL,NULL,?,NULL,NULL,NULL)",(x.id,x.id))
        db.execute("INSERT INTO account VALUES('w',?,'TEST','OPEN',?)",(x.id,x.id))
        db.execute("INSERT INTO inventory VALUES('w',?,'food','0','food_unit','p','1','agriculture')",(x.id,))
        db.execute("INSERT INTO r03_firm_plan VALUES('w',?,'a',?,?,?,0,?,0,NULL)",(x.id,x.capacity,x.wage,x.markup,e.tick+1))
        entry(db,e.command,[('household','CREDIT',x.capital),(x.id,'DEBIT',x.capital)],tick=e.tick)
    def expand(db,e,k):
        scope(e); id=e.payload['firm']; extra=e.payload['extra']
        row=db.execute("""SELECT f.pending_capacity,e.status,f.effective_at FROM r03_firm_plan f JOIN enterprise e
          ON e.world_id=f.world_id AND e.enterprise_id=f.enterprise_id WHERE f.world_id='w' AND f.enterprise_id=?""",(id,)).fetchone()
        deny(row and row[0]==0 and row[1]=='TEST_ACTIVE' and row[2]<=e.tick,'NO_ACTIVE_EXPANSION_SLOT')
        cost=extra*100
        deny(balance(db,id)>=cost,'FIRM_LIQUIDITY')
        entry(db,e.command,[(id,'CREDIT',cost),('external','DEBIT',cost)],tick=e.tick)
        db.execute("UPDATE r03_firm_plan SET pending_capacity=?,pending_at=? WHERE world_id='w' AND enterprise_id=?",(extra,e.tick+1,id))
    def valid_period(p):
        return set(p)=={'demand','input_price','tax_bps'} and all(type(v) is int and 0<=v<=10**6 for v in p.values()) and p['input_price']>0 and p['tax_bps']<=10000
    def period(db,e,k):
        scope(e)
        db.execute("""UPDATE r03_firm_plan SET capacity=capacity+pending_capacity,pending_capacity=0,pending_at=NULL
                      WHERE world_id='w' AND pending_at<=?""",(e.tick,))
        rows=db.execute("""SELECT f.enterprise_id,f.capacity,f.wage,f.markup,f.idle,e.status
           FROM r03_firm_plan f JOIN enterprise e ON e.world_id=f.world_id AND e.enterprise_id=f.enterprise_id
           WHERE f.world_id='w' AND f.effective_at<=? ORDER BY f.enterprise_id""",(e.tick,)).fetchall()
        fs=[Firm(id,cap,w,m,idle,status=='TEST_ACTIVE') for id,cap,w,m,idle,status in rows]
        labor=None if labor_provider is None else labor_provider(db,e.tick,fs)
        worker_accounts=() if labor is None else tuple(account for jobs in labor.values() for account,_ in jobs)
        cash={id:balance(db,id) for id in ('household','transport','treasury','external',*(f.id for f in fs),*worker_accounts)}
        stocks={f.id:int(db.execute("SELECT quantity FROM inventory WHERE world_id='w' AND enterprise_id=? AND item_id='food'",(f.id,)).fetchone()[0]) for f in fs}
        upstream=int(db.execute("SELECT quantity FROM inventory WHERE world_id='w' AND enterprise_id='transport' AND item_id='transport'").fetchone()[0])
        result=clear(fs,cash,stocks,upstream,**e.payload,labor=labor)
        for f in result['flows']:
            entry(db,e.command+'-'+f['id'],[(f['payer'],'CREDIT',f['amount']),(f['payee'],'DEBIT',f['amount'])],tick=e.tick)
        db.execute("UPDATE inventory SET quantity=? WHERE world_id='w' AND enterprise_id='transport' AND item_id='transport'",(str(result['input_stock']),))
        for f in fs:
            id=f.id; q=result['output'][id]
            if q:
                batch=e.command+'-'+id
                db.execute("INSERT INTO production_batch VALUES('w',?,?,'COMMITTED',?)",(batch,str(e.tick),id))
                for suffix,direction,product,unit in [('input','INPUT_CONSUMED','transport','trip'),('output','OUTPUT_PRODUCED','agriculture','food_unit')]:
                    db.execute("INSERT INTO production_movement VALUES('w',?,?,?,?,?,'p','1',?)",(batch+'-'+suffix,direction,str(q),unit,batch,product))
            db.execute("UPDATE inventory SET quantity=? WHERE world_id='w' AND enterprise_id=? AND item_id='food'",(str(result['stocks'][id]),id))
            db.execute("UPDATE r03_firm_plan SET idle=? WHERE world_id='w' AND enterprise_id=?",(result['idle'][id],id))
            if id in result['suspended']:
                db.execute("UPDATE enterprise SET status='TEST_DORMANT' WHERE world_id='w' AND enterprise_id=?",(id,))
            tax=result['tax'][id]
            if tax:
                oid=e.command+'-tax-'+id
                db.execute("INSERT INTO tax_assessment VALUES('w',?,?,'TEST',?,'TEST_ISSUED')",(oid,amount(tax),e.tick))
                db.execute("INSERT INTO financial_obligation VALUES('w',?,?,'TEST',?,'SETTLED',NULL)",(oid,amount(tax),e.tick))
                db.execute("INSERT INTO obligation_source VALUES('w',?,'primary','TAX_ASSESSMENT','PRIMARY',?,NULL,NULL,NULL,NULL,NULL,NULL)",(oid,oid))
                flow=next(x for x in result['flows'] if x['kind']=='TAX' and x['payer']==id)
                db.execute("INSERT INTO payment_allocation VALUES('w',?,?,'TEST',?,?)",('alloc-'+oid,amount(tax),oid,e.command+'-'+flow['id']))
        if payroll_hook is not None: payroll_hook(db,e,result)
        require(all(balance(db,id)==v for id,v in result['cash'].items()),'journal mismatch')
        return result
    for realm,kind,validator,handler in [('EE','RegisterStartup',valid,register),('EE','ExpandStartup',grow_valid,expand),('MM','ClearStartupMarket',valid_period,period)]:
        if kind!='ClearStartupMarket' or register_market:
            kernel.registry.register(realm,kind,'1',validator,handler)
    return period
