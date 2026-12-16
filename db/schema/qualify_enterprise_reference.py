"""Competitive entry, price competition, capacity growth, dormancy and atomicity."""
import json
from qualify_roots import Checks
from qualify_multisector_reference import seed,runtime
from qualify_economic_reference import balance
from runtime_reference import tx,Envelope
from enterprise_market_reference import Firm,clear
from enterprise_lifecycle_reference import DDL,Startup,install

def main():
    c=Checks()
    fs=[Firm('cheap',10,10,5),Firm('expensive',10,10,20)]
    cash={'cheap':1000,'expensive':1000,'household':1000,'transport':0,'treasury':0,'external':0}
    zero={'cheap':0,'expensive':0}
    normal=clear(fs,cash,zero,20,15,10)
    c.ok('cheapest supplier first',normal['sold']=={'cheap':10,'expensive':5})
    c.ok('no cash or stock creation',sum(normal['cash'].values())==sum(cash.values()) and normal['input_stock']==5)
    c.ok('stable ordering',normal==clear(list(reversed(fs)),cash,zero,20,15,10))
    c.ok('scarcity constrains output',sum(clear(fs,cash,zero,3,15,10)['output'].values())==3)
    c.ok('liquidity constrains output',clear(fs,{**cash,'cheap':0},zero,20,15,10)['output']['cheap']==0)
    db=seed()
    try:
        db.executescript(DDL)
        with tx(db): db.execute("UPDATE inventory SET quantity='50' WHERE world_id='w' AND enterprise_id='transport' AND item_id='transport'")
        k=runtime(); install(k,[Startup('cheap',10,10,5,3000),Startup('expensive',10,10,20,3000),Startup('unfunded',10,10,1,20000)])
        def put(id,realm,kind,tick,p):
            with tx(db): k.enqueue(db,Envelope('w',id,id,realm,kind,'1',tick,'OWNER_EXECUTION',0,None,p))
        for id in ('cheap','expensive','unfunded'): put('register-'+id,'EE','RegisterStartup',20,{'firm':id})
        put('expand','EE','ExpandStartup',21,{'firm':'cheap','extra':5})
        for tick in (21,22,23):
            put('market-'+str(tick),'MM','ClearStartupMarket',tick,{'demand':10,'input_price':10,'tax_bps':1000})
        opening=sum(balance(db,id) for id in ('household','transport','treasury','external','firm','agriculture','bank'))
        def run(id,expected='APPLIED'): c.ok(id,k.dispatch(db,'w',id)==expected)
        k.advance(db,'w',20,'OWNER_EXECUTION')
        c.reject('interrupted entry',lambda:k.dispatch(db,'w','register-cheap',True),(RuntimeError,))
        c.ok('entry rollback',db.execute("SELECT count(*) FROM r03_firm_plan").fetchone()==(0,))
        run('register-cheap');run('register-expensive');run('register-unfunded','REJECTED')
        c.ok('capital actually transferred',balance(db,'household')==14000 and balance(db,'cheap')==3000 and balance(db,'expensive')==3000)
        c.ok('no free money on registration',sum(balance(db,id) for id in ('household','transport','treasury','external','firm','agriculture','bank','cheap','expensive'))==opening)
        k.advance(db,'w',21,'OWNER_EXECUTION');run('expand')
        c.ok('investment paid, capacity delayed',balance(db,'cheap')==2500 and db.execute("SELECT capacity,pending_capacity FROM r03_firm_plan WHERE enterprise_id='cheap'").fetchone()==(10,5))
        c.reject('interrupted market',lambda:k.dispatch(db,'w','market-21',True),(RuntimeError,))
        c.ok('market rollback',db.execute("SELECT count(*) FROM production_batch").fetchone()==(0,))
        run('market-21')
        c.ok('actual output and input provenance',db.execute("SELECT count(*) FROM production_movement").fetchone()==(2,))
        c.ok('first market no extra capacity',db.execute("SELECT capacity FROM r03_firm_plan WHERE enterprise_id='cheap'").fetchone()==(10,))
        c.ok('market replay',k.dispatch(db,'w','market-21')=='REPLAY')
        k.advance(db,'w',22,'OWNER_EXECUTION');run('market-22')
        c.ok('paid expansion effective',db.execute("SELECT capacity,pending_capacity FROM r03_firm_plan WHERE enterprise_id='cheap'").fetchone()==(15,0))
        c.ok('inactive competitor becomes dormant not deleted',db.execute("SELECT status FROM enterprise WHERE enterprise_id='expensive'").fetchone()==('TEST_DORMANT',))
        k.advance(db,'w',23,'OWNER_EXECUTION');run('market-23')
        c.ok('dormant firm retains its cash',balance(db,'expensive')==3000)
        c.ok('real tax settlements',db.execute("SELECT count(*) FROM payment_allocation").fetchone()==(3,))
        c.ok('cash conservation over three markets',sum(balance(db,id) for id in ('household','transport','treasury','external','firm','agriculture','bank','cheap','expensive'))==opening)
        c.ok('upstream stock reconciled',db.execute("SELECT quantity FROM inventory WHERE enterprise_id='transport' AND item_id='transport'").fetchone()==('20',))
        c.ok('no FK violations',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'status':'R03_ENTERPRISE_REFERENCE_ONLY','checks':len(c.items),'results':c.items},indent=2))
    finally: db.close()
if __name__=='__main__':main()
