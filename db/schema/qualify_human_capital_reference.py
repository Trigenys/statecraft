"""Training, migration, retirement and actual labor/production consequences."""
import json
from qualify_roots import Checks
from qualify_multisector_reference import seed,runtime
from qualify_economic_reference import balance,entry
from qualify_simulation import lift
from runtime_reference import tx,Envelope
from enterprise_lifecycle_reference import DDL as FIRMS,Startup,install as enterprise
from labor_reference import DDL as LABOR,Vacancy,install as labor,allocations,payroll,indicators
from human_capital_reference import DDL,Course,install

def main():
    c=Checks(); db=seed()
    try:
        lift(db,'employment_contract')
        db.executescript(FIRMS+LABOR+DDL)
        with tx(db):
            db.execute("UPDATE inventory SET quantity='50' WHERE world_id='w' AND enterprise_id='transport' AND item_id='transport'")
            db.execute("INSERT INTO territory VALUES('p','1','rural-t','Rural','LOCAL_ADMINISTRATIVE','2020-01-01',NULL,'t')")
            db.executemany("INSERT INTO cohort VALUES('w',?,?,'RESIDENT_POPULATION','c','p','1',?)",[('urban',3,'t'),('rural',1,'rural-t')])
            for actor in ('c-worker','remote'): db.execute("INSERT INTO character VALUES('w',?,'CITIZEN','ALIVE')",(actor,))
            for actor in ('b','c-worker','remote'):
                db.execute("INSERT INTO account_owner VALUES('w',?,'CHARACTER',?,NULL,NULL,NULL,NULL,NULL)",('owner-'+actor,actor))
                db.execute("INSERT INTO account VALUES('w',?,'TEST','OPEN',?)",('worker-'+actor,'owner-'+actor))
            for actor in ('c-worker','remote'):
                entry(db,'fund-'+actor,[('household','CREDIT',200),('worker-'+actor,'DEBIT',200)])
            db.executemany("INSERT INTO r03_worker VALUES('w',?,?,?,?,?,?)",[
              ('a','household',90,'t',10,5),('b','worker-b',80,'t',10,5),
              ('c-worker','worker-c-worker',20,'t',10,5),('remote','worker-remote',99,'rural-t',10,5)])
            for actor,cohort,age in [('a','urban',61),('b','urban',30),('c-worker','urban',25),('remote','rural',28)]:
                db.execute("INSERT INTO cohort_membership VALUES('w',?,'initial',0,NULL,?)",(actor,cohort))
                db.execute("INSERT INTO r03_age_profile VALUES('w',?,?,20)",(actor,age))
        k=runtime(); enterprise(k,[Startup('cheap',10,10,5,3000),Startup('expensive',10,20,20,3000)],allocations,payroll)
        labor(k,[Vacancy('cheap',50,2),Vacancy('expensive',70,1)],
          {'a':('cheap',),'b':('expensive',),'c-worker':('cheap',),'remote':('cheap',)})
        install(k,[Course('agri',1,100,40)])
        def put(id,realm,kind,tick,p,phase='OWNER_EXECUTION'):
            with tx(db): k.enqueue(db,Envelope('w',id,id,realm,kind,'1',tick,phase,0,None,p))
        for id in ('cheap','expensive'): put('register-'+id,'EE','RegisterStartup',20,{'firm':id})
        put('match','EE','MatchLabor',21,{})
        put('train','PD','StartTraining',21,{'actor':'c-worker','course':'agri'})
        put('duplicate-training','PD','StartTraining',21,{'actor':'c-worker','course':'agri'})
        put('early-retire','PD','RetireWorker',21,{'actor':'a'})
        put('move','PD','MoveWorker',22,{'actor':'remote','destination':'urban'})
        put('match-22','EE','MatchLabor',22,{})
        put('retire','PD','RetireWorker',24,{'actor':'a'},'DUE_AUTHORITY')
        put('match-24','EE','MatchLabor',24,{})
        put('market','MM','ClearStartupMarket',24,{'demand':15,'input_price':10,'tax_bps':1000})
        accounts=('household','transport','treasury','external','firm','agriculture','bank','worker-b','worker-c-worker','worker-remote')
        opening=sum(balance(db,x) for x in accounts)
        def run(id,expected='APPLIED'): c.ok(id,k.dispatch(db,'w',id)==expected)
        def skill(): return db.execute("SELECT skill FROM r03_worker WHERE actor='c-worker'").fetchone()[0]
        k.advance(db,'w',20,'OWNER_EXECUTION');run('register-cheap');run('register-expensive')
        k.advance(db,'w',21,'OWNER_EXECUTION');run('match')
        c.ok('initial skill and geography mismatch',indicators(db,21)=={'workforce':4,'employed':2,'unemployed':2})
        c.reject('training interruption',lambda:k.dispatch(db,'w','train',True),(RuntimeError,))
        c.ok('training rollback',skill()==20 and balance(db,'worker-c-worker')==200 and db.execute("SELECT count(*) FROM r03_training").fetchone()==(0,))
        run('train');run('duplicate-training','REJECTED');run('early-retire','REJECTED')
        c.ok('tuition paid without immediate skill gain',skill()==20 and balance(db,'worker-c-worker')==100)
        k.advance(db,'w',22,'DUE_AUTHORITY');run('complete-train')
        c.ok('skill acquired at completion',skill()==60)
        c.ok('completion replay',k.dispatch(db,'w','complete-train')=='REPLAY' and skill()==60)
        k.advance(db,'w',22,'OWNER_EXECUTION')
        c.reject('migration interruption',lambda:k.dispatch(db,'w','move',True),(RuntimeError,))
        c.ok('migration rollback',db.execute("SELECT total FROM cohort WHERE cohort_id='rural'").fetchone()==(1,) and balance(db,'worker-remote')==200)
        run('move')
        c.ok('population conserved and geographically redistributed',db.execute("SELECT cohort_id,total FROM cohort ORDER BY cohort_id").fetchall()==[('rural',0),('urban',4)])
        c.ok('named membership and flow linked',db.execute("SELECT actor FROM r03_named_move WHERE flow_id='move'").fetchone()==('remote',) and db.execute("SELECT count(*) FROM cohort_membership WHERE character_id='remote' AND valid_interval_to IS NULL AND cohort_018_cohort_id='urban'").fetchone()==(1,))
        c.ok('mobility costs actually paid',balance(db,'worker-remote')==150)
        run('match-22')
        c.ok('migrant recruited',db.execute("SELECT enterprise_109_enterprise_id FROM employment_contract WHERE character_111_character_id='remote'").fetchone()==('cheap',))
        c.ok('training does not guarantee job',indicators(db,22)=={'workforce':4,'employed':3,'unemployed':1})
        k.advance(db,'w',24,'DUE_AUTHORITY')
        c.reject('retirement interruption',lambda:k.dispatch(db,'w','retire',True),(RuntimeError,))
        c.ok('retirement rollback',indicators(db,24)=={'workforce':4,'employed':3,'unemployed':1})
        run('retire')
        c.ok('retirement removes from labor force not population',indicators(db,24)=={'workforce':3,'employed':2,'unemployed':1} and db.execute("SELECT sum(total) FROM cohort").fetchone()==(4,))
        k.advance(db,'w',24,'OWNER_EXECUTION');run('match-24')
        c.ok('trained applicant fills released vacancy',db.execute("SELECT enterprise_109_enterprise_id FROM employment_contract WHERE character_111_character_id='c-worker'").fetchone()==('cheap',))
        c.ok('retiree not rehired',db.execute("SELECT count(*) FROM employment_contract WHERE character_111_character_id='a' AND status='TEST_ACTIVE'").fetchone()==(0,))
        run('market')
        c.ok('trained and migrant workers paid',balance(db,'worker-c-worker')==150 and balance(db,'worker-remote')==200)
        c.ok('labor supplies 15 output units',db.execute("SELECT sum(CAST(quantity AS INTEGER)) FROM production_movement WHERE direction='OUTPUT_PRODUCED'").fetchone()==(15,))
        c.ok('money conserved',sum(balance(db,x) for x in (*accounts,'cheap','expensive'))==opening)
        c.ok('foreign keys intact',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'status':'R03_HUMAN_CAPITAL_REFERENCE_ONLY','checks':len(c.items),'results':c.items,'indicators':indicators(db,24)},indent=2))
    finally: db.close()
if __name__=='__main__':main()
