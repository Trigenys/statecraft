"""R03 network: model checks and existing journal/inventory/tax transaction checks."""
from dataclasses import replace,asdict
import argparse
import json
from qualify_roots import Checks
from qualify_simulation import lift
from qualify_economic_reference import seed as financial_seed, entry, balance, amount
from qualify_transactions import cents
from runtime_reference import Registry,Kernel,Envelope,tx,require
from multisector_reference import RECIPES,CASH,Policy,Recipe,step,trajectory

def model():
    c=Checks(); p=Policy()
    baseline=trajectory(RECIPES,[p])[0]
    shock=trajectory(RECIPES,[replace(p,fuel_loss=80)])[0]
    c.ok('baseline prices reflect recipe costs',baseline['prices']=={'firm':100,'transport':150,'agriculture':200})
    c.ok('shock raises fuel price',shock['prices']['firm']>100)
    c.ok('premium propagates into transport and agriculture',shock['prices']['transport']>150 and shock['prices']['agriculture']>200)
    shortage=trajectory(RECIPES,[replace(p,fuel_loss=90,import_limit=0)])[0]
    c.ok('physical bottleneck limits downstream production',shortage['outputs']['transport']==10 and shortage['outputs']['agriculture']==10)
    c.ok('actual tax receipts shrink under scarcity',sum(shortage['tax_collected'].values())<sum(baseline['tax_collected'].values()))
    subsidized=trajectory(RECIPES,[replace(p,fuel_loss=80,subsidy_per_import=60)])[0]
    c.ok('subsidy moderates downstream price',subsidized['prices']==baseline['prices'] and subsidized['subsidy']>0)
    controlled=trajectory(RECIPES,[replace(p,fuel_loss=90,import_limit=0,controlled_fuel=True)])[0]
    c.ok('fixed prices do not eliminate shortage',controlled['prices']['firm']==100 and controlled['outputs']['agriculture']==10)
    scenario=[p,replace(p,fuel_loss=80),replace(p,fuel_loss=90,import_limit=0),p,p,p]
    h=trajectory(RECIPES,scenario)
    c.ok('cash and stock carry across periods',all(a['closing_cash']==b['opening_cash'] and a['closing_stock']==b['opening_stock'] for a,b in zip(h,h[1:])))
    c.ok('all periods conserve cash',all(sum(x['closing_cash'].values())==sum(CASH.values()) for x in h))
    c.ok('deterministic trajectory',h==trajectory(RECIPES,scenario))
    c.ok('input order independent',h==trajectory(tuple(reversed(RECIPES)),scenario))
    cycle=(RECIPES[0],Recipe('transport',30,20,30,(('agriculture',1),),10),RECIPES[2])
    c.reject('cyclic recipe rejected',lambda:trajectory(cycle,[p]))
    c.reject('negative opening cash rejected',lambda:trajectory(RECIPES,[p],{**CASH,'firm':-1}))
    poor=trajectory(RECIPES,[p],{**CASH,'transport':0})[0]
    c.ok('unfunded intermediate production constrained',poor['outputs']['transport']==0 and poor['outputs']['agriculture']==0)
    cases=[trajectory(RECIPES,[replace(p,fuel_loss=l,import_limit=i,subsidy_per_import=s)])[0]
           for l in (0,50,90) for i in (0,20,80) for s in (0,30,60)]
    c.ok('27 sensitivity combinations reconcile',len(cases)==27 and all(sum(x['closing_cash'].values())==sum(CASH.values()) for x in cases))
    return c.items,{'baseline':baseline,'shock':shock,'scarcity':shortage,'subsidized':subsidized,
                   'trajectory':[{k:x[k] for k in ('prices','outputs','closing_cash','closing_stock','tax_collected')} for x in h]}

def seed():
    db=financial_seed()
    lift(db,'product_definition','tax_assessment','scheduled_event')
    with tx(db):
        for s in ('transport','agriculture'):
            db.execute("INSERT INTO enterprise VALUES('w',?,'TEST_FACTORY','TEST_ACTIVE','p','1','t','c')",(s,))
            db.execute("INSERT INTO account_owner VALUES('w',?,'ENTERPRISE',NULL,NULL,?,NULL,NULL,NULL)",(s,s))
            db.execute("INSERT INTO account VALUES('w',?,'TEST','OPEN',?)",(s,s))
            entry(db,'open-'+s,[(s,'DEBIT',CASH[s]),('opening-offset','CREDIT',CASH[s])])
        for s,owner,unit in [('firm','fuel-firm','litre'),('transport','transport','trip'),('agriculture','agriculture','food_unit')]:
            db.execute("INSERT INTO product_definition VALUES('p','1',?,?,?,'TEST')",(s,s,unit))
            db.execute("INSERT INTO inventory VALUES('w',?,?,'0',?,'p','1',?)",(owner,s,unit,s))
        db.execute("UPDATE world_session SET phase='DUE_AUTHORITY' WHERE world_id='w'")
    return db

def cash(db): return {s:balance(db,s) for s in CASH}
def stocks(db): return {s:int(q) for s,q in db.execute("SELECT item_id,quantity FROM inventory WHERE world_id='w'")}
def snapshot(db):
    return {t:sorted(db.execute(f'SELECT * FROM "{t}"').fetchall(),key=repr) for t in
      ('journal_entry','posting','inventory','tax_assessment','financial_obligation','obligation_source','payment_allocation','command_receipt','scheduled_event')}

def persist_result(db,e,result,owners):
    for f in result['flows']:
        entry(db,e.command+'-'+f['id'],[(f['payee'],'DEBIT',f['amount']),(f['payer'],'CREDIT',f['amount'])],tick=e.tick)
    for s,v in result['closing_stock'].items():
        require(db.execute("UPDATE inventory SET quantity=? WHERE world_id='w' AND enterprise_id=? AND item_id=?",(str(v),owners[s],s)).rowcount==1,'missing inventory owner')
    for s,v in result['tax_assessed'].items():
        if not v: continue
        oid=e.command+'-tax-'+s; collected=result['tax_collected'][s]
        db.execute("INSERT INTO tax_assessment VALUES('w',?,?,'TEST',?,'TEST_ISSUED')",(oid,amount(v),e.tick))
        db.execute("INSERT INTO financial_obligation VALUES('w',?,?,'TEST',?,?,NULL)",(oid,amount(v),e.tick,'SETTLED' if collected==v else 'OPEN'))
        db.execute("INSERT INTO obligation_source VALUES('w',?,'primary','TAX_ASSESSMENT','PRIMARY',?,NULL,NULL,NULL,NULL,NULL,NULL)",(oid,oid))
        if collected:
            taxflow=next(f for f in result['flows'] if f['kind']=='TAX' and f['payer']==s)
            db.execute("INSERT INTO payment_allocation VALUES('w',?,?,'TEST',?,?)",
                       ('allocation-'+oid,amount(collected),oid,e.command+'-'+taxflow['id']))
    require({s:balance(db,s) for s in result['closing_cash']}==result['closing_cash'],'cash reconciliation failed')
    require({s:int(db.execute("SELECT quantity FROM inventory WHERE world_id='w' AND enterprise_id=? AND item_id=?",(owners[s],s)).fetchone()[0]) for s in owners}==result['closing_stock'],'stock reconciliation failed')


def runtime(recipe_provider=lambda db,tick: RECIPES,tax_provider=lambda db,tick,p: {}):
    reg=Registry()
    def valid(p):
        return set(p)==set(asdict(Policy())) and all(type(v) is (bool if k=='controlled_fuel' else int) for k,v in p.items())
    def handle(db,e,k):
        require(e.world=='w','fixture world only')
        policy=Policy(**e.payload)
        result=step(recipe_provider(db,e.tick),policy,cash(db),stocks(db),tax_rates=tax_provider(db,e.tick,policy))
        persist_result(db,e,result,{'firm':'fuel-firm','transport':'transport','agriculture':'agriculture'})
    reg.register('MM','SettleNetworkPeriod','1',valid,handle)
    return Kernel(reg)

def journal():
    db=seed(); c=Checks()
    try:
        k=runtime(); policies=[Policy(),Policy(fuel_loss=80),Policy(fuel_loss=90,import_limit=0)]
        expected=trajectory(RECIPES,policies)
        c.ok('seed matches model',cash(db)==CASH and stocks(db)=={r.sector:0 for r in RECIPES})
        with tx(db):
            for i,p in enumerate(policies):
                k.enqueue(db,Envelope('w','period-'+str(i),'period-'+str(i),'MM','SettleNetworkPeriod','1',20+i,'OWNER_EXECUTION',0,None,asdict(p)))
        for i,result in enumerate(expected):
            sid='period-'+str(i); k.advance(db,'w',20+i,'OWNER_EXECUTION')
            before=snapshot(db)
            c.reject('fault '+sid,lambda:k.dispatch(db,'w',sid,True),(RuntimeError,))
            c.ok('atomic rollback '+sid,snapshot(db)==before)
            c.ok('applied '+sid,k.dispatch(db,'w',sid)=='APPLIED')
            c.ok('cash and stock reconcile '+sid,cash(db)==result['closing_cash'] and stocks(db)==result['closing_stock'])
            before=snapshot(db)
            c.ok('replay '+sid,k.dispatch(db,'w',sid)=='REPLAY' and snapshot(db)==before)
        total=sum(cents(v) for v, in db.execute("SELECT amount FROM payment_allocation WHERE world_id='w'"))
        c.ok('tax settlements reconcile across periods',total==sum(sum(x['tax_collected'].values()) for x in expected))
        c.ok('journal records actual period clock',set(t for t, in db.execute("SELECT posted_at FROM journal_entry WHERE journal_entry_id LIKE 'period-%'"))=={20,21,22})
        c.ok('foreign keys intact',not db.execute('PRAGMA foreign_key_check').fetchall())
        c.ok('queue drained',k.pending(db,'w')==[])
        return c.items,{'final_cash':cash(db),'final_stock':stocks(db),'tax_collected':total}
    finally: db.close()

if __name__=='__main__':
    lanes={'model':model,'journal':journal}
    p=argparse.ArgumentParser(); p.add_argument('--lot',choices=tuple(lanes),required=True); args=p.parse_args()
    checks,data=lanes[args.lot]()
    print(json.dumps({'status':'R03_NETWORK_REFERENCE_ONLY','checks':len(checks),'results':checks,'data':data},indent=2))
