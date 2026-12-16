"""Bounded foundation B: explicit quality and aggregate measurement provenance."""
import json
from dataclasses import asdict
from qualify_roots import Checks
from qualify_multisector_reference import seed,runtime
from qualify_simulation import lift
from qualify_transactions import cents
from multisector_reference import Policy
from runtime_reference import Envelope,tx,require,canonical,fingerprint

def quality(observed,expected,method):
    require(type(observed) is int and type(expected) is int and 0<=observed<=expected and expected>0,'invalid coverage')
    require(method in ('FIXTURE_ROWS_V1','SETTLED_TAX_V1','VOLUNTARY_SURVEY_V1'),'unknown method')
    return {'version':'1','method':method,'observed':observed,'expected':expected,
            'coverage_bps':observed*10000//expected,'status':'COMPLETE' if observed==expected else 'PARTIAL'}

def dataset(db,rows,expected,source,license):
    require(db.in_transaction,'owner transaction')
    require(type(rows) is list and all(type(x) is int and x>=0 for x in rows),'invalid measurements')
    require(source=={'kind':'SYNTHETIC_FIXTURE','sha256':fingerprint(rows)} and license=='TEST_ONLY','unqualified dataset source/license')
    db.execute("INSERT INTO reference_dataset VALUES('fixture','1','2020-01-01',?,?,?)",(canonical(source),license,canonical(quality(len(rows),expected,'FIXTURE_ROWS_V1'))))

def indicator(db,tick,command):
    require(db.in_transaction,'owner transaction')
    require(db.execute("SELECT status,committed_at FROM command_receipt WHERE world_id='w' AND command_id=?",(command,)).fetchone()==('APPLIED',tick),'missing completed economic period')
    rows=db.execute("""SELECT t.assessment_id,t.amount,a.amount,j.currency,j.posted_at,j.journal_entry_id
      FROM tax_assessment t JOIN obligation_source s ON s.world_id=t.world_id AND s.alt_tax_assessment_assessment_id=t.assessment_id
      AND s.source_kind='TAX_ASSESSMENT' AND s.source_role='PRIMARY'
      JOIN payment_allocation a ON a.world_id=s.world_id AND a.financial_obligation_091_obligation_id=s.obligation_id
      JOIN journal_entry j ON j.world_id=a.world_id AND j.journal_entry_id=a.journal_entry_092_journal_entry_id
      WHERE t.world_id='w' AND t.due_at=? AND t.currency='TEST' AND a.currency='TEST' AND t.status='TEST_ISSUED'
      AND t.assessment_id IN (?,?,?) ORDER BY t.assessment_id""",(tick,*(command+'-tax-'+s for s in ('firm','transport','agriculture')))).fetchall()
    require(len({x[0] for x in rows})==len(rows),'duplicate allocation')
    for assessment,assessed,paid,currency,posted,jid in rows:
        require(currency=='TEST' and posted==tick and cents(paid)<=cents(assessed),'invalid settlement')
        credit=db.execute("SELECT amount FROM posting WHERE world_id='w' AND journal_entry_id=? AND account_086_account_id='treasury' AND side='DEBIT'",(jid,)).fetchall()
        require(credit==[(paid,)],'no matching treasury cash')
    # For this bounded metric all three expected assessments must be evidenced;
    # no absent record is converted into zero.
    require(len(rows)==3,'incomplete tax observations')
    value=sum(cents(x[2]) for x in rows)
    q=quality(len(rows),3,'SETTLED_TAX_V1');q['command']=command
    db.execute("INSERT INTO economic_indicator VALUES('w','tax-cash',?,'1',?,'TEST_minor','network-v1',?,'c')",(str(tick),str(value),canonical(q)))
    return value

def opinion(db,tick,responses):
    require(db.in_transaction,'owner transaction')
    require(type(responses) is dict and all(type(v) is bool for v in responses.values()),'survey must be explicit')
    members=db.execute("""SELECT DISTINCT m.character_id FROM cohort_membership m JOIN character c ON c.world_id=m.world_id AND c.character_id=m.character_id AND c.life_status='ALIVE'
      WHERE m.world_id='w' AND m.cohort_018_cohort_id='survey' AND m.valid_interval_from<=?
      AND (m.valid_interval_to IS NULL OR m.valid_interval_to>?)""",(tick,tick)).fetchall()
    ids={x[0] for x in members}
    require(set(responses)<=ids and len(responses)>=3,'insufficient or out-of-scope responses')
    total=db.execute("SELECT total FROM cohort WHERE world_id='w' AND cohort_id='survey'").fetchone()[0]
    require(total==len(ids),'not a fully named fixture cohort')
    q=quality(len(responses),total,'VOLUNTARY_SURVEY_V1')
    claim={'kind':'TEST_AGGREGATE_SURVEY','support_bps':sum(responses.values())*10000//len(responses),'sample':len(responses)}
    db.execute("INSERT INTO publication VALUES('w','survey-report',?,'PUBLIC')",(tick,))
    db.execute("INSERT INTO information_claim VALUES('w','survey-report','REPORT',NULL,?,'survey-report',NULL)",(canonical(claim),))
    db.execute("INSERT INTO opinion_observation VALUES('w','survey-observation',?,?,'survey','survey-report')",(tick,canonical(q)))
    return claim

def main():
    c=Checks();db=seed()
    try:
        lift(db,'reference_dataset','economic_indicator','opinion_observation')
        rows=[0,5];source={'kind':'SYNTHETIC_FIXTURE','sha256':fingerprint(rows)}
        def attempt(fn):
            with tx(db):return fn()
        c.reject('bad dataset hash',lambda:attempt(lambda:dataset(db,rows,3,dict(source,sha256='wrong'),'TEST_ONLY')))
        c.reject('missing license',lambda:attempt(lambda:dataset(db,rows,3,source,'')))
        attempt(lambda:dataset(db,rows,3,source,'TEST_ONLY'))
        c.ok('observed zero distinct from missing',json.loads(db.execute("SELECT quality FROM reference_dataset").fetchone()[0])==quality(2,3,'FIXTURE_ROWS_V1'))
        c.reject('no evidence no indicator',lambda:attempt(lambda:indicator(db,20,'period')))
        k=runtime()
        with tx(db):k.enqueue(db,Envelope('w','period','period','MM','SettleNetworkPeriod','1',20,'OWNER_EXECUTION',0,None,asdict(Policy())))
        k.advance(db,'w',20,'OWNER_EXECUTION')
        c.ok('actual economic settlement',k.dispatch(db,'w','period')=='APPLIED')
        value=attempt(lambda:indicator(db,20,'period'))
        c.ok('indicator actual taxes in minor units',value==sum(cents(x) for x, in db.execute("SELECT amount FROM payment_allocation")) and value>0)
        c.reject('duplicate indicator version',lambda:attempt(lambda:indicator(db,20,'period')))
        with tx(db):
            for actor in ('c-survey','d-survey'):db.execute("INSERT INTO character VALUES('w',?,'CITIZEN','ALIVE')",(actor,))
            db.execute("INSERT INTO cohort VALUES('w','survey',4,'RESIDENT_POPULATION','c','p','1','t')")
            db.executemany("INSERT INTO cohort_membership VALUES('w',?,'initial',0,NULL,'survey')",[(x,) for x in ('a','b','c-survey','d-survey')])
        c.reject('small survey suppressed',lambda:attempt(lambda:opinion(db,20,{'a':True,'b':False})))
        c.reject('foreign respondent excluded',lambda:attempt(lambda:opinion(db,20,{'a':True,'b':False,'foreign':True})))
        c.ok('no publication for refused survey',not db.execute("SELECT 1 FROM publication WHERE publication_id='survey-report'").fetchone())
        claim=attempt(lambda:opinion(db,20,{'a':True,'b':False,'c-survey':True}))
        c.ok('aggregate only not private responses',claim=={'kind':'TEST_AGGREGATE_SURVEY','support_bps':6666,'sample':3})
        c.ok('coverage distinct from support',json.loads(db.execute("SELECT source_ref FROM opinion_observation").fetchone()[0])==quality(3,4,'VOLUNTARY_SURVEY_V1'))
        c.ok('FK integrity',not db.execute('PRAGMA foreign_key_check').fetchall())
        return c.items
    finally:db.close()
