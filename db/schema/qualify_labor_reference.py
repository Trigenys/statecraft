"""R03 named-worker matching, wages and productive labor constraint."""
import json
from qualify_roots import Checks
from qualify_multisector_reference import seed,runtime
from qualify_economic_reference import balance
from qualify_simulation import lift
from runtime_reference import tx,Envelope
from enterprise_lifecycle_reference import DDL as FIRMS,Startup,install as enterprise
from labor_reference import DDL,Vacancy,install,allocations,payroll,indicators

def main():
    c=Checks(); db=seed()
    try:
        lift(db,'employment_contract')
        db.executescript(FIRMS+DDL)
        with tx(db):
            db.execute("UPDATE inventory SET quantity='50' WHERE world_id='w' AND enterprise_id='transport' AND item_id='transport'")
            db.execute("INSERT INTO character VALUES('w','c-worker','CITIZEN','ALIVE')")
            db.execute("INSERT INTO character VALUES('w','remote','CITIZEN','ALIVE')")
            for actor in ('b','c-worker','remote'):
                db.execute("INSERT INTO account_owner VALUES('w',?,'CHARACTER',?,NULL,NULL,NULL,NULL,NULL)",('owner-'+actor,actor))
                db.execute("INSERT INTO account VALUES('w',?,'TEST','OPEN',?)",('worker-'+actor,'owner-'+actor))
            db.executemany("INSERT INTO r03_worker VALUES('w',?,?,?,?,?,?)",[
                ('a','household',90,'t',10,5),('b','worker-b',80,'t',10,5),
                ('c-worker','worker-c-worker',20,'t',10,5),('remote','worker-remote',99,'other',10,5)])
        k=runtime()
        enterprise(k,[Startup('cheap',10,10,5,3000),Startup('expensive',10,20,20,3000)],allocations,payroll)
        install(k,[Vacancy('cheap',50,1),Vacancy('expensive',70,1)],
            {'a':('cheap',),'b':('cheap','expensive'),'c-worker':('cheap','expensive'),'remote':('cheap','expensive')})
        def put(id,realm,kind,tick,p):
            with tx(db): k.enqueue(db,Envelope('w',id,id,realm,kind,'1',tick,'OWNER_EXECUTION',0,None,p))
        for id in ('cheap','expensive'): put('register-'+id,'EE','RegisterStartup',20,{'firm':id})
        put('match','EE','MatchLabor',21,{})
        put('match-again','EE','MatchLabor',21,{})
        put('market-21','MM','ClearStartupMarket',21,{'demand':10,'input_price':10,'tax_bps':1000})
        put('end','EE','EndEmployment',22,{'employment':'match-b'})
        put('market-22','MM','ClearStartupMarket',22,{'demand':10,'input_price':10,'tax_bps':1000})
        put('rematch','EE','MatchLabor',23,{})
        put('market-23','MM','ClearStartupMarket',23,{'demand':10,'input_price':10,'tax_bps':1000})
        accounts=('household','transport','treasury','external','firm','agriculture','bank','worker-b','worker-c-worker','worker-remote')
        opening=sum(balance(db,x) for x in accounts)
        def run(id,expected='APPLIED'): c.ok(id,k.dispatch(db,'w',id)==expected)
        k.advance(db,'w',20,'OWNER_EXECUTION')
        run('register-cheap');run('register-expensive')
        c.ok('initial unemployment',indicators(db,20)=={'workforce':4,'employed':0,'unemployed':4})
        k.advance(db,'w',21,'OWNER_EXECUTION')
        c.reject('interrupted matching',lambda:k.dispatch(db,'w','match',True),(RuntimeError,))
        c.ok('matching rolled back',db.execute("SELECT count(*) FROM employment_contract").fetchone()==(0,))
        run('match');run('match-again')
        c.ok('one job per worker and preference respected',db.execute("SELECT character_111_character_id,enterprise_109_enterprise_id FROM employment_contract ORDER BY character_111_character_id").fetchall()==[('a','cheap'),('b','expensive')])
        c.ok('skill and location constraints',indicators(db,21)=={'workforce':4,'employed':2,'unemployed':2})
        c.reject('interrupted payroll',lambda:k.dispatch(db,'w','market-21',True),(RuntimeError,))
        c.ok('no wage or batch after rollback',db.execute("SELECT count(*) FROM wage_obligation").fetchone()==(0,) and db.execute("SELECT count(*) FROM production_batch").fetchone()==(0,))
        run('market-21')
        c.ok('labor limits each firm to five units',db.execute("SELECT quantity FROM production_movement WHERE direction='OUTPUT_PRODUCED' ORDER BY quantity").fetchall()==[('5',),('5',)])
        c.ok('wages paid to actual worker',balance(db,'worker-b')==100 and db.execute("SELECT amount FROM wage_obligation ORDER BY amount").fetchall()==[('0.50',),('1.00',)])
        c.ok('wage receipts exactly linked',db.execute("SELECT count(*) FROM obligation_source WHERE source_kind='WAGE_OBLIGATION'").fetchone()==(2,))
        c.ok('payroll replay cannot double pay',k.dispatch(db,'w','market-21')=='REPLAY' and balance(db,'worker-b')==100)
        k.advance(db,'w',22,'OWNER_EXECUTION');run('end')
        c.ok('termination raises unemployment',indicators(db,22)=={'workforce':4,'employed':1,'unemployed':3})
        run('market-22')
        c.ok('unstaffed firm does not produce or pay wages',db.execute("SELECT count(*) FROM production_batch WHERE period='22' AND enterprise_108_enterprise_id='expensive'").fetchone()==(0,) and balance(db,'worker-b')==100)
        k.advance(db,'w',23,'OWNER_EXECUTION');run('rematch');run('market-23')
        c.ok('worker can reenter labor market',indicators(db,23)=={'workforce':4,'employed':2,'unemployed':2} and balance(db,'worker-b')==200)
        c.ok('ended contract retained',db.execute("SELECT status,valid_interval_to FROM employment_contract WHERE employment_id='match-b'").fetchone()==('TEST_ENDED',22))
        c.ok('conserved money',sum(balance(db,x) for x in (*accounts,'cheap','expensive'))==opening)
        c.ok('no foreign-key violations',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'status':'R03_LABOR_REFERENCE_ONLY','checks':len(c.items),'results':c.items,'indicators':indicators(db,23)},indent=2))
    finally: db.close()
if __name__=='__main__':main()
