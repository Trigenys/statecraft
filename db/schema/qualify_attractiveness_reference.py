"""R03 competitive grants and fiscal sunset, integrated into the existing economic kernel."""
from dataclasses import asdict
import json
from qualify_roots import Checks
from qualify_multisector_reference import seed,cash,stocks,runtime
from qualify_economic_reference import entry,balance,amount
from multisector_reference import Policy,RECIPES,step
from attractiveness_reference import DDL,Applicant,Call,install,relief_rates
from runtime_reference import tx,Envelope

def main():
    db=seed(); c=Checks()
    try:
        db.executescript(DDL)
        with tx(db):
            db.execute("INSERT INTO bill VALUES('w','aid-bill','1','ADOPTED',1)")
            db.execute("INSERT INTO enacted_act VALUES('w','aid-act','1',2,3,'EFFECTIVE','aid-bill','1')")
            db.execute("INSERT INTO appropriation VALUES('w','aid','60.00','TEST',0,NULL,'aid-act','1')")
            db.execute("INSERT INTO territory VALUES('p','1','other-t','Other','COUNTRY','2020-01-01',NULL,NULL)")
            for eid,territory in [('rival','t'),('outside','other-t')]:
                db.execute("INSERT INTO enterprise VALUES('w',?,'TEST_FACTORY','TEST_ACTIVE','p','1',?,'c')",(eid,territory))
                db.execute("INSERT INTO account_owner VALUES('w',?,'ENTERPRISE',NULL,NULL,?,NULL,NULL,NULL)",(eid,eid))
                db.execute("INSERT INTO account VALUES('w',?,'TEST','OPEN',?)",(eid,eid))
            db.execute("INSERT INTO r03_tax_relief VALUES('w','temporary','agriculture','t',24,26,200,'aid-act','1')")
        classification={'firm':('fuel-firm','energy'),'transport':('transport','transport'),'agriculture':('agriculture','agriculture')}
        def rates(db,tick,p): return relief_rates(db,tick,p,classification)
        k=runtime(tax_provider=rates)
        install(k,Call('agri','agriculture','t',20,22,6000,'aid-act','aid'),[
          Applicant('agriculture','agriculture','agriculture',90,4000,23),
          Applicant('rival','rival','agriculture',90,4000,23),
          Applicant('outside','outside','agriculture',100,4000,23),
          Applicant('transport','transport','transport',100,4000,23)])
        def put(id,realm,kind,tick,enterprise=None):
            p={'call':'agri'}
            if enterprise is not None:p['enterprise']=enterprise
            with tx(db): k.enqueue(db,Envelope('w',id,id,realm,kind,'1',tick,'OWNER_EXECUTION',0,None,p))
        put('open','PA','OpenFundingCall',20)
        put('rival','EE','SubmitApplication',20,'rival')
        put('agri','EE','SubmitApplication',20,'agriculture')
        put('duplicate','EE','SubmitApplication',21,'agriculture')
        put('wrong-sector','EE','SubmitApplication',21,'transport')
        put('wrong-territory','EE','SubmitApplication',21,'outside')
        put('early-select','PF','SelectAwards',21)
        put('late','EE','SubmitApplication',22,'agriculture')
        put('select','PF','SelectAwards',22)
        put('early-pay','PF','PayGrant',22,'agriculture')
        put('verify','PA','VerifyGrant',23,'agriculture')
        put('pay','PF','PayGrant',23,'agriculture')
        with tx(db):
            for tick in (24,26):
                id='period-'+str(tick)
                k.enqueue(db,Envelope('w',id,id,'MM','SettleNetworkPeriod','1',tick,'OWNER_EXECUTION',0,None,asdict(Policy())))
        opening=cash(db)
        def advance(t): k.advance(db,'w',t,'OWNER_EXECUTION')
        def run(id,expected='APPLIED'): c.ok(id,k.dispatch(db,'w',id)==expected)
        advance(20);run('open');run('rival');run('agri')
        c.ok('publication and applications no spending',cash(db)==opening)
        advance(21)
        for id in ('duplicate','wrong-sector','wrong-territory','early-select'):run(id,'REJECTED')
        advance(22);run('late','REJECTED')
        c.reject('interrupted award',lambda:k.dispatch(db,'w','select',True),(RuntimeError,))
        c.ok('award rollback no commitment',db.execute("SELECT count(*) FROM commitment").fetchone()==(0,))
        run('select')
        c.ok('equal score tie resolved by stable id',db.execute("SELECT enterprise_id FROM r03_award").fetchall()==[('agriculture',)])
        c.ok('unfunded candidate retained',db.execute("SELECT status FROM r03_application WHERE enterprise_id='rival'").fetchone()==('UNFUNDED',))
        c.ok('award reserves but no cash',cash(db)==opening and db.execute("SELECT amount,status FROM commitment").fetchone()==('40.00','RESERVED'))
        run('early-pay','REJECTED')
        advance(23);run('verify')
        c.reject('interrupted grant transfer',lambda:k.dispatch(db,'w','pay',True),(RuntimeError,))
        c.ok('payment rollback no cash',cash(db)==opening)
        run('pay')
        c.ok('grant actual transfer',balance(db,'treasury')==opening['treasury']-4000 and balance(db,'agriculture')==opening['agriculture']+4000)
        c.ok('grant distinct from procurement and debt',db.execute("SELECT count(*) FROM procurement_contract").fetchone()==(0,) and db.execute("SELECT count(*) FROM public_debt").fetchone()==(0,))
        c.ok('grant replay idempotent',k.dispatch(db,'w','pay')=='REPLAY' and balance(db,'agriculture')==opening['agriculture']+4000)
        c.ok('outside active interval no relief',rates(db,23,Policy())=={} and rates(db,26,Policy())=={})
        advance(24)
        c.ok('sector targeted rate only',rates(db,24,Policy())=={'agriculture':200})
        baseline=step(RECIPES,Policy(),cash(db),stocks(db))
        reduced=step(RECIPES,Policy(),cash(db),stocks(db),tax_rates=rates(db,24,Policy()))
        c.ok('same production no automatic uplift',baseline['outputs']==reduced['outputs'])
        c.ok('tax relief lowers assessment only in target sector',reduced['tax_assessed']['agriculture']<baseline['tax_assessed']['agriculture'] and all(reduced['tax_assessed'][s]==baseline['tax_assessed'][s] for s in ('firm','transport')))
        run('period-24')
        c.ok('relief reflected in actual treasury and assessments',cash(db)==reduced['closing_cash'] and db.execute("SELECT amount FROM tax_assessment WHERE assessment_id='period-24-tax-agriculture'").fetchone()==(amount(reduced['tax_assessed']['agriculture']),))
        advance(26)
        normal=step(RECIPES,Policy(),cash(db),stocks(db))
        run('period-26')
        c.ok('sunset restores normal rate and actual cash',cash(db)==normal['closing_cash'])
        c.ok('no shadow fiscal cash',sum(cash(db).values())==sum(opening.values()) and balance(db,'rival')==0 and balance(db,'outside')==0)
        c.ok('foreign keys intact',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'status':'ATTRACTIVENESS_REFERENCE_ONLY','checks':len(c.items),'results':c.items,
           'award_minor':4000,'tax_baseline_minor':baseline['tax_assessed']['agriculture'],'tax_reduced_minor':reduced['tax_assessed']['agriculture']},indent=2))
    finally: db.close()
if __name__=='__main__':main()
