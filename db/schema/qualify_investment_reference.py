"""Investment lifecycle, existing cash/appropriation/milestone records and economic effects."""
from dataclasses import asdict
import json
from qualify_roots import Checks
from qualify_simulation import lift
from qualify_multisector_reference import seed,cash,stocks,runtime
from qualify_economic_reference import balance,entry
from multisector_reference import Policy,step,RECIPES
from investment_reference import Project,install,recipes_at
from runtime_reference import tx,Envelope

def snapshot(db):
    return {t:sorted(db.execute(f'SELECT * FROM "{t}"').fetchall(),key=repr) for t in
      ('infrastructure_project','commitment','financial_obligation','obligation_source','payment_allocation','journal_entry','posting',
       'delivery_milestone','public_asset','asset_capacity_contribution','procurement_contract','command_receipt','scheduled_event','inventory')}

def main():
    db=seed(); c=Checks()
    try:
        lift(db,'public_asset','procurement_contract')
        with tx(db):
            db.execute("INSERT INTO bill VALUES('w','investment-bill','1','ADOPTED',1)")
            db.execute("INSERT INTO enacted_act VALUES('w','investment-act','1',2,3,'EFFECTIVE','investment-bill','1')")
            db.execute("INSERT INTO appropriation VALUES('w','investment','60.00','TEST',0,NULL,'investment-act','1')")
            db.execute("INSERT INTO public_service VALUES('w','irrigation','LOCAL_WATER_SERVICE','litre_per_tick')")
        k=runtime(recipes_at); install(k,[Project('irrigate',4000,10,'transport',22),Project('rival',4000,10,'transport',22)])
        def put(id,realm,kind,tick,p='irrigate'):
            with tx(db): k.enqueue(db,Envelope('w',id,id,realm,kind,'1',tick,'OWNER_EXECUTION',0,None,{'project':p}))
        put('propose','IP','ProposeProject',20)
        put('propose-rival','IP','ProposeProject',20,'rival')
        put('reserve','PF','AuthorizeProject',21)
        put('reserve-rival','PF','AuthorizeProject',21,'rival')
        put('early-verify','IP','VerifyProject',21)
        put('early-pay','PF','PayProject',21)
        put('early-commission','IP','CommissionProject',21)
        put('verify','IP','VerifyProject',22)
        put('pay','PF','PayProject',23)
        put('commission','IP','CommissionProject',24)
        with tx(db): k.enqueue(db,Envelope('w','economic-period','economic-period','MM','SettleNetworkPeriod','1',25,'OWNER_EXECUTION',0,None,asdict(Policy())))
        opening=cash(db)
        k.advance(db,'w',20,'OWNER_EXECUTION')
        c.ok('proposal applied',k.dispatch(db,'w','propose')=='APPLIED')
        c.ok('rival proposal applied',k.dispatch(db,'w','propose-rival')=='APPLIED')
        c.ok('proposal no spending or capacity',cash(db)==opening and recipes_at(db,20)==RECIPES)
        k.advance(db,'w',21,'OWNER_EXECUTION')
        before=snapshot(db)
        c.reject('interrupted authorization',lambda:k.dispatch(db,'w','reserve',True),(RuntimeError,))
        c.ok('authorization rollback',snapshot(db)==before)
        c.ok('reserve budget',k.dispatch(db,'w','reserve')=='APPLIED')
        c.ok('reservation does not spend cash',cash(db)==opening)
        c.ok('competing project denied',k.dispatch(db,'w','reserve-rival')=='REJECTED')
        for sid in ('early-verify','early-pay','early-commission'):
            c.ok(sid+' refused',k.dispatch(db,'w',sid)=='REJECTED')
        c.ok('only one commitment',db.execute("SELECT count(*) FROM commitment").fetchone()==(1,))
        c.ok('construction still no capacity',recipes_at(db,21)==RECIPES)
        k.advance(db,'w',22,'OWNER_EXECUTION')
        c.ok('verified milestone',k.dispatch(db,'w','verify')=='APPLIED')
        c.ok('obligation is not payment',cash(db)==opening and db.execute("SELECT status FROM financial_obligation").fetchone()==('OPEN',))
        c.ok('verified but not commissioned',recipes_at(db,22)==RECIPES)
        k.advance(db,'w',23,'OWNER_EXECUTION')
        before=snapshot(db)
        c.reject('interrupted payment',lambda:k.dispatch(db,'w','pay',True),(RuntimeError,))
        c.ok('payment rollback',snapshot(db)==before)
        c.ok('verified obligation paid',k.dispatch(db,'w','pay')=='APPLIED')
        c.ok('actual cash transfer',balance(db,'treasury')==opening['treasury']-4000 and balance(db,'transport')==opening['transport']+4000)
        c.ok('commitment and obligation settled',db.execute("SELECT status FROM commitment").fetchone()==('SETTLED',) and db.execute("SELECT status FROM financial_obligation").fetchone()==('SETTLED',))
        c.ok('payment replay no extra spending',k.dispatch(db,'w','pay')=='REPLAY' and balance(db,'treasury')==opening['treasury']-4000)
        k.advance(db,'w',24,'OWNER_EXECUTION')
        before=snapshot(db)
        c.reject('interrupted commissioning',lambda:k.dispatch(db,'w','commission',True),(RuntimeError,))
        c.ok('commission rollback',snapshot(db)==before)
        c.ok('asset commissioned',k.dispatch(db,'w','commission')=='APPLIED')
        c.ok('effective capacity delayed to next tick',recipes_at(db,24)==RECIPES and next(r for r in recipes_at(db,25) if r.sector=='agriculture').capacity==30)
        current=cash(db); inventory=stocks(db)
        baseline=step(RECIPES,Policy(),current,inventory)
        improved=step(recipes_at(db,25),Policy(),current,inventory)
        c.ok('productive effect not just nominal capacity',baseline['outputs']['agriculture']==20 and improved['outputs']['agriculture']==30)
        k.advance(db,'w',25,'OWNER_EXECUTION')
        c.ok('economy consumes commissioned capacity',k.dispatch(db,'w','economic-period')=='APPLIED' and stocks(db)==improved['closing_stock'] and cash(db)==improved['closing_cash'])
        c.ok('total cash conserved',sum(cash(db).values())==sum(opening.values()))
        c.ok('no duplicate asset capacity',db.execute("SELECT count(*) FROM asset_capacity_contribution").fetchone()==(1,))
        c.ok('foreign keys intact',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'status':'INVESTMENT_REFERENCE_ONLY','checks':len(c.items),'results':c.items,
          'baseline_food_output':baseline['outputs']['agriculture'],'invested_food_output':improved['outputs']['agriculture'],
          'project_cost_minor':4000},indent=2))
    finally: db.close()

if __name__=='__main__': main()
