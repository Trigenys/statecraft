"""Run consolidated reference on matched horizons with rollback/replay and conservation."""
import argparse
import hashlib
import json
from qualify_roots import Checks
from qualify_multisector_reference import seed
from qualify_simulation import lift
from runtime_reference import Envelope,tx,canonical
from enterprise_lifecycle_reference import DDL as FIRMS,Startup
from labor_reference import DDL as LABOR,Vacancy
from multisector_reference import Policy
from unified_reference import DDL,install,cash_total

def fixture(n,shock):
    db=seed(); lift(db,'employment_contract')
    db.executescript(FIRMS+LABOR+DDL)
    with tx(db):
        # The old representative food producer is out of this market; its cash is preserved.
        db.execute("UPDATE enterprise SET status='TEST_DORMANT' WHERE world_id='w' AND enterprise_id='agriculture'")
        db.execute("INSERT INTO account_owner VALUES('w','owner-b','CHARACTER','b',NULL,NULL,NULL,NULL,NULL)")
        db.execute("INSERT INTO account VALUES('w','worker-b','TEST','OPEN','owner-b')")
        db.executemany("INSERT INTO r03_worker VALUES('w',?,?,?,?,?,?)",[('a','household',90,'t',10,5),('b','worker-b',80,'t',10,5)])
    policies=[Policy(fuel_loss=90,import_limit=40) if shock and i==0 else Policy() for i in range(n)]
    k=install([Startup('cheap',10,10,5,3000),Startup('expensive',10,20,20,3000)],
       [Vacancy('cheap',50,1),Vacancy('expensive',70,1)],{'a':('cheap',),'b':('expensive',)},policies,10)
    with tx(db):
        for id in ('cheap','expensive'):
            k.enqueue(db,Envelope('w','register-'+id,'register-'+id,'EE','RegisterStartup','1',20,'OWNER_EXECUTION',0,None,{'firm':id}))
        k.enqueue(db,Envelope('w','match','match','EE','MatchLabor','1',21,'OWNER_EXECUTION',-1,None,{}))
        k.enqueue(db,Envelope('w','unified-0','unified-0','MM','SettleUnifiedPeriod','1',21,'OWNER_EXECUTION',0,None,{'index':0}))
    return db,k

def digest(db):
    tables=('journal_entry','posting','inventory','enterprise','r03_firm_plan','employment_contract','wage_obligation','tax_assessment',
            'financial_obligation','obligation_source','payment_allocation','production_batch','production_movement','r03_unified_period','scheduled_event','command_receipt')
    return hashlib.sha256(canonical({t:sorted(db.execute(f'SELECT * FROM "{t}"').fetchall(),key=repr) for t in tables}).encode()).hexdigest()

def run(n,shock,fault):
    db,k=fixture(n,shock); c=Checks()
    try:
        initial=cash_total(db)
        k.advance(db,'w',20,'OWNER_EXECUTION')
        for id in ('cheap','expensive'): assert k.dispatch(db,'w','register-'+id)=='APPLIED'
        k.advance(db,'w',21,'OWNER_EXECUTION'); assert k.dispatch(db,'w','match')=='APPLIED'
        for i in range(n):
            tick=21+i; sid='unified-'+str(i)
            k.advance(db,'w',tick,'OWNER_EXECUTION')
            if fault and i==n//2:
                before=digest(db)
                c.reject('interrupted composite period',lambda:k.dispatch(db,'w',sid,True),(RuntimeError,))
                c.ok('both markets and successor schedule rollback',digest(db)==before)
            assert k.dispatch(db,'w',sid)=='APPLIED'
            assert cash_total(db)==initial
            if fault and i==n//2:
                before=digest(db)
                c.ok('replay no cash or stock change',k.dispatch(db,'w',sid)=='REPLAY' and digest(db)==before)
        rows=[json.loads(s) for s, in db.execute("SELECT evidence FROM r03_unified_period ORDER BY tick")]
        c.ok('one settlement per tick',len(rows)==n and not k.pending(db,'w'))
        c.ok('physical link each period',all(x['transport_available']-x['transport_remaining']==sum(x['food_output'].values()) for x in rows))
        c.ok('upstream price actually used',all(x['food_price']['cheap']==x['upstream_price']['transport']+15 and x['food_price']['expensive']==x['upstream_price']['transport']+40 for x in rows))
        c.ok('no duplicate legacy market',not db.execute("SELECT 1 FROM scheduled_event WHERE command_kind IN ('SettleNetworkPeriod','ClearStartupMarket')").fetchone())
        c.ok('no legacy agriculture output',not db.execute("SELECT 1 FROM production_batch WHERE enterprise_108_enterprise_id='agriculture'").fetchone())
        c.ok('labor bounds all output',all(sum(x['food_output'].values())<=10 for x in rows))
        c.ok('money conserved all periods',all(x['cash_total']==initial for x in rows) and cash_total(db)==initial)
        c.ok('foreign keys intact',not db.execute('PRAGMA foreign_key_check').fetchall())
        return digest(db),rows,c.items
    finally: db.close()

def main(n):
    c=Checks()
    clean,history,checks=run(n,True,False)
    replay,again,fault_checks=run(n,True,True)
    _,normal,normal_checks=run(n,False,False)
    c.ok('deterministic recovery trajectory',clean==replay and history==again)
    c.ok('shock transmitted into food offer prices',history[0]['food_price']['cheap']>normal[0]['food_price']['cheap'])
    c.ok('same opening cash for counterfactual',history[0]['cash_total']==normal[0]['cash_total'])
    print(json.dumps({'status':'R03_CONSOLIDATED_REFERENCE_ONLY','periods':n,'checks':len(checks)+len(fault_checks)+len(normal_checks)+len(c.items),'results':checks+fault_checks+normal_checks+c.items,'first':history[0],'last':history[-1]},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--periods',type=int,choices=(12,36,120),required=True);main(p.parse_args().periods)
