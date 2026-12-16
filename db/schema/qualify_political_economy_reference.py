"""Actual shock, restricted observations, authorized fiscal response and matched no-response path."""
import json
from qualify_roots import Checks
from qualify_multisector_reference import seed
from qualify_simulation import lift
from qualify_authority_reference import change
from qualify_transactions import knowledge
from runtime_reference import Envelope,tx,canonical
from enterprise_lifecycle_reference import DDL as FIRMS,Startup
from labor_reference import DDL as LABOR,Vacancy
from unified_reference import DDL as PERIOD,cash_total
from multisector_reference import Policy
from authority_reference import Authority,Competence,Request
from political_economy_reference import DDL,install

def run(shock,budget,fault=False,social=False,collective=None,dialogue=None,electoral=False,crises=False,after_period=None):
    db=seed(); c=Checks()
    try:
        lift(db,'employment_contract','rule_version','domain_fact','agent_intent')
        db.executescript(FIRMS+LABOR+PERIOD+DDL)
        source=canonical({'kind':'TEST_COMPETENCE','pack':'p','version':'1'})
        with tx(db):
            db.execute("UPDATE enterprise SET status='TEST_DORMANT' WHERE world_id='w' AND enterprise_id='agriculture'")
            db.execute("INSERT INTO account_owner VALUES('w','owner-b','CHARACTER','b',NULL,NULL,NULL,NULL,NULL)")
            db.execute("INSERT INTO account VALUES('w','worker-b','TEST','OPEN','owner-b')")
            db.executemany("INSERT INTO r03_worker VALUES('w',?,?,?,?,?,?)",[('a','household',90,'t',10,5),('b','worker-b',80,'t',10,5)])
            for actor in ('minister','executive','outsider'): db.execute("INSERT INTO character VALUES('w',?,'CITIZEN','ALIVE')",(actor,))
            db.execute("INSERT INTO rule_version VALUES('w','authority-law','1',0,50,0,?,'c')",(source,))
            for office,kind in [('o','LOCAL_COUNCILLOR'),('x','LOCAL_EXECUTIVE')]:
                db.execute("INSERT INTO office_definition VALUES('w',?,'1',?,0,NULL,'c',NULL,NULL)",(office,kind))
            db.execute("INSERT INTO jurisdiction VALUES('w','j',0,NULL,'c')")
            db.execute("INSERT INTO link_ma_037_territory_jurisdiction VALUES('p','1','t','w','j')")
            for mid,actor,office in [('ma','minister','o'),('mb','executive','x')]:
                db.execute("INSERT INTO mandate VALUES('w',?,0,50,'ACTIVE',?,?,'1','j',NULL,NULL)",(mid,actor,office))
                change(db,mid,mid+'0','ACTIVE',0,0)
            db.execute("INSERT INTO bill VALUES('w','response-bill','1','ADOPTED',1)")
            db.execute("INSERT INTO enacted_act VALUES('w','response-act','1',2,3,'EFFECTIVE','response-bill','1')")
            db.execute("INSERT INTO appropriation VALUES('w','fuel-response',?,'TEST',0,NULL,'response-act','1')",(budget,))
        if social:
            from civic_economy_reference import DDL as CIVIC,RULE,RULE_SOURCE,install as civic
            from qualify_transactions import activate,DIMENSIONS
            db.executescript(CIVIC)
            for actor,n in [('a',80),('b',20),('outsider',50)]:
                activate(db,'w',actor,'profile-'+actor,{d:n if d=='neuroticism' else 50 for d in DIMENSIONS})
            with tx(db):
                db.execute("INSERT INTO rule_version VALUES('w',?,'1',0,50,0,?,'c')",(RULE,RULE_SOURCE))
                db.executemany("INSERT INTO r03_civic_opinion VALUES('w',?,50)",[(x,) for x in ('a','b','outsider')])
        if collective is not None:
            require_social= social
            assert require_social
            from collective_reference import DDL as COLLECTIVE,Association,install as collective_install
            db.executescript(COLLECTIVE)
            with tx(db):
                db.execute("INSERT INTO organization VALUES('w','association','COMMUNITY_ASSOCIATION','ACTIVE')")
                db.executemany("INSERT INTO organization_membership VALUES('w','association',?,'initial',0,NULL,'ACTIVE')",[(x,) for x in ('a','b')])
            if dialogue is not None:
                from dialogue_reference import DDL as DIALOGUE,install as dialogue_install
                db.executescript(DIALOGUE)
            if electoral:
                assert dialogue is not None
                from electoral_memory_reference import DDL as ELECTORAL,RULE as ELECTION_RULE,install as electoral_install
                db.executescript(ELECTORAL)
                with tx(db):
                    db.execute("INSERT INTO character VALUES('w','challenger','CITIZEN','ALIVE')")
                    db.execute("INSERT INTO rule_version VALUES('w',?,'1',0,50,0,?,'c')",(ELECTION_RULE,canonical({'kind':'TEST_PLURALITY'})))
                    db.execute("INSERT INTO constituency VALUES('p','1','seat','LOCAL_ELECTORAL','2020-01-01',NULL)")
                    db.execute("INSERT INTO election VALUES('w','local-election',28,29,'SCHEDULED','x','1','p','1','seat',?,'1')",(ELECTION_RULE,))
                    db.execute("INSERT INTO electorate_snapshot VALUES('w','local-election','s1',20,'FROZEN',?,'1')",(ELECTION_RULE,))
                    for option,actor in [('incumbent','executive'),('challenger','challenger')]:
                        db.execute("INSERT INTO candidacy VALUES('w',?,'INDEPENDENT','REGISTERED',20,?,NULL,'local-election')",(option,actor))
                        db.execute("INSERT INTO election_option VALUES('w','local-election',?,'CANDIDATE','ADMISSIBLE')",(option,))
                        db.execute("INSERT INTO link_ma_163_candidacy_election_option VALUES('w',?,'local-election',?)",(option,option))
                    for actor,participates in [('a',1),('b',1),('outsider',0)]:
                        db.execute("INSERT INTO r03_credibility VALUES('w',?,'executive',50)",(actor,))
                        db.execute("INSERT INTO r03_frozen_voter VALUES('w','local-election',?,49,50,?)",(actor,participates))
            def social_factory(kernel):
                receive=None
                if dialogue is not None:
                    accountability=electoral_install(kernel,('a','b'),'executive') if electoral else None
                    receive=dialogue_install(kernel,a,Request('executive','mb','c','j','t','DIALOGUE','authority-law','1'),
                        dialogue['kind'],{'a':True,'b':dialogue['accept']},dialogue['deliver'],on_verified=accountability)
                after=collective_install(kernel,[Association('association',2,collective['capacity'],8 if dialogue is not None else 3)],
                    {('association','a'):True,('association','b'):collective['consent']},on_receive=receive)
                return civic(kernel,('a','b'),on_appraisal=after)
        else:
            social_factory=(lambda kernel:civic(kernel,('a','b'))) if social else None
        a=Authority([Competence('p','1','fixture','authority-law','1',source,'o','1','PROPOSE'),
            Competence('p','1','fixture','authority-law','1',source,'x','1','SUBSIDIZE',1200,'TEST'),
            Competence('p','1','fixture','authority-law','1',source,'x','1','DIALOGUE')])
        minister=Request('minister','ma','c','j','t','PROPOSE','authority-law','1')
        executive=Request('executive','mb','c','j','t','SUBSIDIZE','authority-law','1')
        p=Policy(fuel_loss=90,import_limit=40) if shock else Policy()
        crisis_factory=None
        if crises:
            from govsim_endogenous_reference import install as crisis_install,Rule
            crisis_factory=lambda kernel,events:crisis_install(kernel,events,[Rule('energy-short',80,2),Rule('energy-long',80,4)])
        k=install(a,minister,executive,[Startup('cheap',10,10,5,3000),Startup('expensive',10,20,20,3000)],
            [Vacancy('cheap',50,1),Vacancy('expensive',70,1)],{'a':('cheap',),'b':('expensive',)},[p]*3,10,social=social_factory,crisis=crisis_factory)
        with tx(db):
            for id in ('cheap','expensive'):
                k.enqueue(db,Envelope('w','register-'+id,'register-'+id,'EE','RegisterStartup','1',20,'OWNER_EXECUTION',0,None,{'firm':id}))
            k.enqueue(db,Envelope('w','match','match','EE','MatchLabor','1',21,'OWNER_EXECUTION',-1,None,{}))
            k.enqueue(db,Envelope('w','unified-0','unified-0','MM','SettleUnifiedPeriod','1',21,'OWNER_EXECUTION',0,None,{'index':0}))
            if electoral:
                k.enqueue(db,Envelope('w','open-election','open-election','EP','OpenFictionalElection','1',28,'AUTONOMOUS_INTENT',0,None,{'election':'local-election'}))
        opening=cash_total(db); outcomes={}
        while k.pending(db,'w'):
            sid,tick,phase,*_=k.pending(db,'w')[0]
            k.advance(db,'w',tick,phase)
            e,_=k.read(db,'w',sid)
            if e.kind=='DecideFuelSubsidy' and fault and budget=='12.00':
                c.reject('interrupted decision',lambda:k.dispatch(db,'w',sid,True),(RuntimeError,))
                c.ok('decision rollback no reservation',db.execute("SELECT count(*) FROM r03_subsidy_decision").fetchone()==(0,) and db.execute("SELECT count(*) FROM commitment").fetchone()==(0,))
            if social and e.kind=='AppraiseEconomicBulletin' and fault and tick==22 and e.payload['actor']=='a':
                before=db.execute("SELECT stress FROM character_psychology WHERE character_id='a'").fetchone()
                c.reject('interrupted citizen appraisal',lambda:k.dispatch(db,'w',sid,True),(RuntimeError,))
                c.ok('appraisal rollback',db.execute("SELECT stress FROM character_psychology WHERE character_id='a'").fetchone()==before and db.execute("SELECT count(*) FROM r03_civic_appraisal").fetchone()==(0,))
            if collective is not None and e.kind=='ReviewPetition' and fault and tick==22:
                c.reject('interrupted collective decision',lambda:k.dispatch(db,'w',sid,True),(RuntimeError,))
                c.ok('no petition or review after rollback',db.execute("SELECT count(*) FROM r03_collective_review").fetchone()==(0,) and db.execute("SELECT count(*) FROM collective_demand").fetchone()==(0,))
            if dialogue is not None and e.kind=='DeliverDialogueReport' and fault:
                c.reject('interrupted report delivery',lambda:k.dispatch(db,'w',sid,True),(RuntimeError,))
                c.ok('delivery rollback no proof',db.execute("SELECT proof_fact FROM r03_dialogue").fetchone()==(None,))
            if electoral and e.kind=='PollFictionalElectorate' and fault:
                c.reject('interrupted poll',lambda:k.dispatch(db,'w',sid,True),(RuntimeError,))
                c.ok('no ballot after rollback',db.execute("SELECT count(*) FROM ballot").fetchone()==(0,))
            if crises and e.kind=='OpenEnergyCrisis' and fault:
                before=db.execute("SELECT count(*) FROM domain_fact").fetchone()
                c.reject('interrupted crisis opening',lambda:k.dispatch(db,'w',sid,True),(RuntimeError,))
                c.ok('crisis rollback',db.execute("SELECT count(*) FROM domain_fact").fetchone()==before)
            outcomes[e.kind]=k.dispatch(db,'w',sid)
            if crises and e.kind in ('OpenEnergyCrisis','AssessEnergyCrisis'):
                c.ok('crisis replay '+sid,k.dispatch(db,'w',sid)=='REPLAY')
            if electoral and e.kind in ('ReadCommitmentResult','PollFictionalElectorate','CertifyFictionalElection'):
                c.ok('electoral replay '+sid,k.dispatch(db,'w',sid)=='REPLAY')
            if dialogue is not None and e.kind in ('OfferDialogue','AnswerDialogue','DeliverDialogueReport','VerifyDialogue'):
                c.ok('dialogue replay '+sid,k.dispatch(db,'w',sid)=='REPLAY')
            if collective is not None and e.kind in ('ReviewPetition','ReceivePetition'):
                c.ok('collective replay '+sid,k.dispatch(db,'w',sid)=='REPLAY')
            if social and e.kind=='AppraiseEconomicBulletin':
                c.ok('appraisal replay '+sid,k.dispatch(db,'w',sid)=='REPLAY')
            if e.kind=='PublishEnergyReport':
                c.ok('publication not knowledge',knowledge(db,'w','minister',tick)==[] and knowledge(db,'w','executive',tick)==[])
            if e.kind=='TransmitReport':
                c.ok('transmission not executive observation',knowledge(db,'w','executive',tick)==[])
            if e.kind=='DecideFuelSubsidy' and outcomes[e.kind]=='APPLIED':
                c.ok('decision reserves but has not spent',db.execute("SELECT status FROM commitment").fetchone()==('RESERVED',) and db.execute("SELECT actual FROM r03_subsidy_decision").fetchone()==(None,))
                c.ok('decision replay',k.dispatch(db,'w',sid)=='REPLAY')
            c.ok('cash conserved '+sid,cash_total(db)==opening)
            if after_period is not None and e.kind=='SettleUnifiedPeriod' and outcomes[e.kind]=='APPLIED':
                after_period(db,k,e.tick)
        periods=[json.loads(s) for s, in db.execute("SELECT evidence FROM r03_unified_period ORDER BY tick")]
        c.ok('three committed periods',len(periods)==3)
        c.ok('outsider not exposed',knowledge(db,'w','outsider',23)==[])
        c.ok('no direct executive diagnostic',not any(x[0].startswith('diagnostic-') for x in knowledge(db,'w','executive',23)))
        c.ok('no premature subsidy',periods[0]['subsidy']==periods[1]['subsidy']==0)
        c.ok('FK integrity',not db.execute('PRAGMA foreign_key_check').fetchall())
        if shock and budget=='12.00':
            c.ok('actual authorized subsidy only on third period',periods[2]['subsidy']==1200 and db.execute("SELECT actual FROM r03_subsidy_decision").fetchone()==(1200,))
            c.ok('actual cost settles reserved commitment',db.execute("SELECT amount,status FROM commitment").fetchone()==('12.00','SETTLED'))
        elif shock:
            c.ok('insufficient budget rejects decision',outcomes.get('DecideFuelSubsidy')=='REJECTED' and periods[2]['subsidy']==0)
        else:
            c.ok('normal evidence no escalation', 'TransmitReport' not in outcomes and 'DecideFuelSubsidy' not in outcomes and periods[2]['subsidy']==0)
        if crises:
            facts=[json.loads(raw) for raw, in db.execute("SELECT source_ref FROM domain_fact WHERE source_realm='MO' AND json_valid(source_ref) AND json_extract(source_ref,'$.event') IN ('CrisisOpened','CrisisAssessed') ORDER BY commit_sequence")]
            opened=[f['source'] for f in facts if f['event']=='CrisisOpened']
            assessed=[f['source'] for f in facts if f['event']=='CrisisAssessed']
            c.ok('two independent crisis deadlines only for shock',len(opened)==len(assessed)==(2 if shock else 0))
            if shock:
                actual={f['rule']:f['severity'] for f in assessed}
                c.ok('deadline assessed from actual third period',actual['energy-short']==max(0,100-periods[2]['upstream_output']['firm']))
                c.ok('missing fresh evidence stays unconfirmed',actual['energy-long'] is None and next(x for x in assessed if x['rule']=='energy-long')['state']=='active.unconfirmed' and not next(x for x in assessed if x['rule']=='energy-long')['fresh'])
            c.ok('crisis does not add financial effects',len(db.execute("SELECT * FROM r03_subsidy_decision").fetchall())==(1 if shock and budget=='12.00' else 0))
        if social:
            rows=db.execute("SELECT actor,source_fact,stress_after,trust_after FROM r03_civic_appraisal ORDER BY source_fact,actor").fetchall()
            c.ok('two readers each appraise three public outcomes',len(rows)==6)
            c.ok('unexposed profile unchanged',db.execute("SELECT stress FROM character_psychology WHERE character_id='outsider'").fetchone()==(50,) and db.execute("SELECT trust FROM r03_civic_opinion WHERE actor='outsider'").fetchone()==(50,))
            c.ok('five stable traits retained per profile',db.execute("SELECT count(*) FROM character_trait_state").fetchone()==(15,) and db.execute("SELECT character_id,value FROM character_trait_state WHERE dimension='neuroticism' ORDER BY character_id").fetchall()==[('a',80),('b',20),('outsider',50)])
            c.ok('all other traits unchanged',not db.execute("SELECT 1 FROM character_trait_state WHERE dimension!='neuroticism' AND value!=50").fetchone())
            c.ok('no confidential report in citizen memory',all(x[0].startswith('bulletin-') for actor in ('a','b') for x in knowledge(db,'w',actor,24)))
            c.ok('appraisal receipts reconcile',db.execute("SELECT count(*) FROM character_appraisal_receipt").fetchone()==(6,))
            if shock:c.ok('same outcome heterogeneous short-term stress',rows[0][2]>rows[1][2])
            if collective is not None:
                reviews=db.execute("SELECT period,eligible,supporters,reason FROM r03_collective_review ORDER BY period").fetchall()
                petitions=db.execute("SELECT status FROM collective_demand ORDER BY demand_id").fetchall()
                deliveries=db.execute("SELECT count(*) FROM r03_petition_delivery").fetchone()[0]
                c.ok('three association reviews',len(reviews)==3)
                c.ok('no outsider ballot',not db.execute("SELECT 1 FROM r03_civic_ballot WHERE actor='outsider'").fetchone())
                c.ok('each member votes at most once per period',db.execute("SELECT count(*) FROM r03_civic_ballot").fetchone()==(6,))
                c.ok('post-collective FK integrity',not db.execute('PRAGMA foreign_key_check').fetchall())
                result=dict(reviews=reviews,petitions=petitions,deliveries=deliveries)
                if dialogue is not None:
                    result['dialogue']=db.execute("SELECT offer_kind,status FROM r03_dialogue").fetchall()
                    result['tasks']=db.execute("SELECT status FROM task").fetchall()
                    result['outcomes']=db.execute("SELECT status FROM task_outcome").fetchall()
                    result['cases']=db.execute('SELECT status FROM "case"').fetchall()
                    result['reports']=[json.loads(x) for x, in db.execute("SELECT source_ref FROM information_claim WHERE claim_id LIKE 'dialogue-report-%'")]
                if electoral:
                    result['credibility']=db.execute("SELECT observer,score FROM r03_credibility ORDER BY observer").fetchall()
                    result['revisions']=db.execute("SELECT count(*) FROM r03_credibility_revision").fetchone()[0]
                    result['election']=db.execute("SELECT status FROM election WHERE election_id='local-election'").fetchone()[0]
                    result['votes']=db.execute("SELECT election_option_162_option_id,votes,seats FROM result_allocation ORDER BY election_option_162_option_id").fetchall()
                    result['turnout']=db.execute("SELECT turnout FROM r03_poll_run").fetchone()[0]
                    c.ok('unexposed voter has no political memory',knowledge(db,'w','outsider',29)==[])
                    c.ok('no automatic new mandate',db.execute("SELECT count(*) FROM mandate").fetchone()==(2,))
                    c.ok('electoral FK integrity',not db.execute('PRAGMA foreign_key_check').fetchall())
                return periods,c.items,rows,result
            return periods,c.items,rows
        return periods,c.items
    finally: db.close()
def main():
    aided,a=run(True,'12.00',True); unaided,b=run(True,'1.00'); normal,c=run(False,'12.00')
    checks=Checks()
    checks.ok('same shock until decision',aided[:2]==unaided[:2])
    checks.ok('subsidy lowers actual downstream offer',aided[2]['food_price']['cheap']<unaided[2]['food_price']['cheap'])
    print(json.dumps({'status':'R03_POLITICAL_ECONOMY_REFERENCE_ONLY','checks':len(a)+len(b)+len(c)+len(checks.items),
        'results':a+b+c+checks.items,'aided':aided,'unaided':unaided,'normal':normal},indent=2))
if __name__=='__main__':main()
