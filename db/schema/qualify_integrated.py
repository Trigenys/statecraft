"""Executable bounded vertical slice: persistent crisis -> report -> appropriation -> repair.
Only disposable research databases; no production activation or national law.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
from threading import Barrier

from qualify import scripts
from qualify_roots import ROOT, Checks, require, tx, canonical, receipt, seed_rule, fixture
from qualify_transactions import activate, DIMENSIONS, cents
from qualify_simulation import lift

from runtime_reference import PHASES, Registry, Kernel, Envelope
from causal_reference import EventRegistry, PolicyRegistry, Plan
# Fixed synthetic scenario and versioned owner contracts; NOT a generic scheduler or authority engine.
STAGES={
    'Disrupt':('EC',20,'OWNER_EXECUTION',{'loss':30},None),
    'Report':('MO',20,'PUBLICATION_OBSERVATION',{},'Disrupt'),
    'Reserve':('PF',21,'OWNER_EXECUTION',{'amount':'40.00'},'Report'),
    'Repair':('IP',22,'OWNER_EXECUTION',{'restored':30},'Reserve'),
}


def connect(path):
    db=sqlite3.connect(path,isolation_level=None,timeout=10)
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA recursive_triggers=ON')
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('PRAGMA synchronous=FULL')
    return db


def seed(path):
    db=fixture()
    try:
        seed_rule(db)
        lift(db,'scheduled_event','public_asset','incident')
        with tx(db):
            db.execute("INSERT INTO territory VALUES('fiction','1','t','Test','COUNTRY','2020-01-01',NULL,NULL)")
            db.executemany("INSERT INTO character VALUES(?,?,'CITIZEN','ALIVE')",[('w','a'),('w','b'),('other','a')])
            db.execute("INSERT INTO public_service VALUES('w','water','LOCAL_WATER_SERVICE','litre_per_tick')")
            db.execute("INSERT INTO public_asset VALUES('w','pump','SERVICE_EQUIPMENT','TEST_READY','fiction','1','t','c')")
            db.execute("INSERT INTO asset_capacity_contribution VALUES('w','initial','100','litre_per_tick',0,NULL,'water','pump')")
            db.execute("INSERT INTO appropriation VALUES('w','emergency','100.00','TEST',0,NULL,'act','1')")
            db.execute("UPDATE world_session SET logical_time=20,phase='DUE_AUTHORITY' WHERE world_id='w'")
        # Activation is fixture bootstrap at the same tick, before the owner phase.
        activate(db,'w','a','activate-a',{d:50 for d in DIMENSIONS})
        activate(db,'w','b','activate-b',{d:50 for d in DIMENSIONS})
        with tx(db): schedule(db,'Disrupt')
        dst=connect(path)
        try: db.backup(dst)
        finally: dst.close()
    finally: db.close()


def clock(db):
    return kernel().clock(db,'w')


def schedule(db,kind):
    realm,tick,phase,payload,cause=STAGES[kind]
    kernel().enqueue(db,Envelope('w','s-'+kind,'c-'+kind,realm,kind,'1',tick,phase,0,'f-'+cause if cause else None,payload))


def advance(db,tick,phase):
    kernel().advance(db,'w',tick,phase)


def cap(db,tick):
    return sum(int(x[0]) for x in db.execute("""SELECT capacity FROM asset_capacity_contribution
      WHERE world_id='w' AND public_service_182_service_id='water' AND valid_interval_from<=?
      AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(tick,tick)))


def revise_capacity(db,kind,tick,delta):
    row=db.execute("""SELECT contribution_id,capacity,valid_interval_from FROM asset_capacity_contribution
      WHERE world_id='w' AND public_asset_183_asset_id='pump' AND valid_interval_to IS NULL""").fetchone()
    require(row and row[2]<tick and 0<=int(row[1])+delta<=100,'invalid physical impact')
    db.execute("UPDATE asset_capacity_contribution SET valid_interval_to=? WHERE world_id='w' AND contribution_id=?",(tick,row[0]))
    db.execute("INSERT INTO asset_capacity_contribution VALUES('w',?,?,'litre_per_tick',?,NULL,'water','pump')",
               ('cap-'+kind,str(int(row[1])+delta),tick))


def verify_source(db,e,source):
    # Exact persisted source for each synthetic owner, not a general legal or provenance registry.
    w=e.world
    if e.kind=='Disrupt':
        return source=={'incident':'incident','capacity':cap(db,e.tick)} and db.execute("SELECT 1 FROM incident WHERE world_id=? AND incident_id='incident' AND occurred_at=?",(w,e.tick)).fetchone()==(1,)
    if e.kind=='Report':
        return source=={'publication':'report','observation':'obs'} and db.execute("""SELECT 1 FROM publication p JOIN information_claim c
          ON c.world_id=p.world_id AND c.publication_123_publication_id=p.publication_id
          JOIN actor_observation o ON o.world_id=c.world_id AND o.claim_claim_id=c.claim_id
          WHERE p.world_id=? AND p.publication_id='report' AND o.observation_id='obs' AND c.source_fact_id=?""",(w,e.cause)).fetchone()==(1,)
    if e.kind=='Reserve':
        return source=={'commitment':'repair-budget','task':'repair'} and db.execute("SELECT 1 FROM commitment WHERE world_id=? AND commitment_id='repair-budget' AND status='RESERVED' AND task_096_task_id='repair'",(w,)).fetchone()==(1,)
    if e.kind=='Repair':
        return source=={'task':'repair','capacity':cap(db,e.tick)} and db.execute("SELECT 1 FROM task WHERE world_id=? AND task_id='repair' AND status='DONE'",(w,)).fetchone()==(1,)
    return False


def causal():
    events=EventRegistry()
    for kind,(realm,_,_,_,_) in STAGES.items():
        events.register(realm,kind,'1',kind,verify_source)
    policies=PolicyRegistry(events)
    # These are scenario rules, separate from the generic router and owner adapters.
    policies.register('report-loss','1',('EC','Disrupt','1'),lambda f:
        [Plan('report','MO','Report','1',{},0,'PUBLICATION_OBSERVATION')] if f.source['capacity']<100 else [])
    policies.register('reserve-repair','1',('MO','Report','1'),lambda f:
        [Plan('reserve','PF','Reserve','1',{'amount':'40.00'},1,'OWNER_EXECUTION')])
    policies.register('repair-after-reserve','1',('PF','Reserve','1'),lambda f:
        [Plan('repair','IP','Repair','1',{'restored':30},1,'OWNER_EXECUTION')])
    return events,policies


def mutate(db,kind,payload,tick):
    if kind=='Disrupt':
        loss=payload['loss']
        db.execute("INSERT INTO incident VALUES('w','incident','SERVICE_DISRUPTION','TEST',?,NULL,NULL)",(tick,))
        db.execute("INSERT INTO asset_incident_impact VALUES('w','impact',?,'litre_per_tick',?,'test-impact-v1','pump','incident')",(str(-loss),tick))
        revise_capacity(db,kind,tick,-loss)
        db.execute("INSERT INTO crisis_state VALUES('w','crisis','OPEN',?)",(canonical({'from':tick}),))
        db.execute("INSERT INTO link_ma_138_incident_crisis_state VALUES('w','incident','crisis')")
        return {'incident':'incident','capacity':cap(db,tick)}
    if kind=='Report':
        require(cap(db,tick)==70,'report must match service state')
        db.execute("INSERT INTO publication VALUES('w','report',?,'PUBLIC')",(tick,))
        db.execute("INSERT INTO information_claim VALUES('w','claim','REPORT',NULL,?,'report','f-Disrupt')",(canonical({'kind':'FACT'}),))
        # Only a observes; public availability does not automatically imply exposure.
        db.execute("INSERT INTO actor_observation VALUES('w','obs',?,'PUBLIC','a','claim',NULL)",(tick,))
        db.execute("INSERT INTO memory VALUES('w','memory',?,50,'a','obs')",(tick,))
        return {'publication':'report','observation':'obs'}
    if kind=='Reserve':
        row=db.execute("""SELECT p."limit",p.currency FROM appropriation p JOIN enacted_act a
          ON a.world_id=p.world_id AND a.act_id=p.enacted_act_088_act_id AND a.version=p.enacted_act_088_version
          WHERE p.world_id='w' AND p.appropriation_id='emergency' AND a.status='EFFECTIVE' AND a.effective_at<=?
          AND p.valid_interval_from<=? AND (p.valid_interval_to IS NULL OR p.valid_interval_to>?)""",(tick,tick,tick)).fetchone()
        require(row and row[1]=='TEST','no effective budget authority')
        used=sum(cents(a) for a, in db.execute("""SELECT amount FROM commitment WHERE world_id='w'
          AND appropriation_089_appropriation_id='emergency' AND status IN ('RESERVED','PARTLY_PAID','SETTLED')"""))
        require(used+cents(payload['amount'])<=cents(row[0]),'budget exceeded')
        db.execute("INSERT INTO commitment VALUES('w','repair-budget',?,'RESERVED','emergency',NULL)",(payload['amount'],))
        db.execute("INSERT INTO task VALUES('w','repair','ASSIGNED',22,NULL,NULL,NULL,'ACT',NULL,'act','1',NULL,NULL)")
        db.execute("UPDATE commitment SET task_096_task_id='repair' WHERE world_id='w' AND commitment_id='repair-budget'")
        return {'commitment':'repair-budget','task':'repair'}
    if kind=='Repair':
        require(db.execute("SELECT 1 FROM commitment WHERE world_id='w' AND commitment_id='repair-budget' AND status='RESERVED' AND task_096_task_id='repair'").fetchone(),'no reserved budget')
        require(db.execute("SELECT 1 FROM task WHERE world_id='w' AND task_id='repair' AND status='ASSIGNED'").fetchone(),'no assigned repair')
        revise_capacity(db,kind,tick,payload['restored'])
        db.execute("UPDATE task SET status='DONE' WHERE world_id='w' AND task_id='repair'")
        db.execute("UPDATE crisis_state SET status='RESOLVED' WHERE world_id='w' AND crisis_id='crisis'")
        return {'task':'repair','capacity':cap(db,tick)}
    raise ValueError('unknown command')


def kernel():
    registry=Registry()
    for kind,(realm,tick,phase,payload,cause) in STAGES.items():
        def validate(candidate,expected=payload):
            return canonical(candidate)==canonical(expected)
        def handle(db,e,runtime,expected_kind=kind):
            require(e.world=='w' and e.kind==expected_kind and e.tick==STAGES[e.kind][1] and e.phase==STAGES[e.kind][2] and e.cause==('f-'+STAGES[e.kind][4] if STAGES[e.kind][4] else None),'wrong scenario identity')
            source=mutate(db,e.kind,e.payload,e.tick)
            events,policies=causal()
            event=events.emit(db,runtime,e,'f-'+e.kind,e.kind,'1',source)
            if e.kind=='Repair':
                db.execute("INSERT INTO task_outcome VALUES('w','repair-outcome','VERIFIED',?,'repair','f-Repair')",(e.tick,))
            policies.route(db,runtime,event)
        registry.register(realm,kind,'1',validate,handle)
    return Kernel(registry)


def dispatch(db,kind,fault=False):
    require(kind in STAGES,'unknown command')
    rows=db.execute("SELECT schedule_id FROM scheduled_event WHERE world_id='w' AND command_kind=?",(kind,)).fetchall()
    require(len(rows)==1,'missing or ambiguous scheduled command')
    return kernel().dispatch(db,'w',rows[0][0],fault=fault)


def appraisal(db,actor,observation,fault=False):
    # Synthetic short-term stress response; never changes Big Five directly.
    with tx(db):
        row=db.execute("""SELECT o.observed_at,c.source_fact_id FROM actor_observation o
          JOIN information_claim c ON c.world_id=o.world_id AND c.claim_id=o.claim_claim_id
          WHERE o.world_id='w' AND o.observation_id=? AND o.character_030_character_id=?
          AND o.visibility='PUBLIC' AND c.source_fact_id='f-Disrupt'""",(observation,actor)).fetchone()
        require(row and row[0]<=clock(db)[0],'no accessible incident exposure')
        old=db.execute("SELECT applied_fact_id FROM character_appraisal_receipt WHERE world_id='w' AND observation_id=? AND rule_id='party-law' AND rule_version='v2'",(observation,)).fetchone()
        if old: return 'REPLAY'
        tick=clock(db)[0]
        require(db.execute("SELECT 1 FROM character_psychology WHERE world_id='w' AND character_id=?",(actor,)).fetchone(),'no profile')
        # No repeated processing of the same event via a second observation in this fixture.
        require(not db.execute("SELECT 1 FROM character_psychology WHERE world_id='w' AND character_id=? AND last_fact_id='f-Disrupt'",(actor,)).fetchone(),'event already appraised')
        seq=db.execute("SELECT coalesce(max(commit_sequence),0)+1 FROM domain_fact WHERE world_id='w'").fetchone()[0]
        fid='appraisal-'+actor
        db.execute("INSERT INTO domain_fact VALUES('w',?,'CA',?,?,?,'party-law','v2',?)",
                   (fid,canonical({'event':'TEST_STRESS','observation':observation,'actor':actor}),tick,tick,seq))
        db.execute("UPDATE character_psychology SET stress=min(100,stress+5),last_revision_at=?,last_fact_id='f-Disrupt' WHERE world_id='w' AND character_id=?",(tick,actor))
        db.execute("INSERT INTO character_appraisal_receipt VALUES('w',?,?,'party-law','v2',?)",(actor,observation,fid))
        db.execute("INSERT INTO causal_link VALUES('w','f-Disrupt',?,'SCENARIO_APPRAISAL',NULL,NULL,NULL)",(fid,))
        if fault: raise RuntimeError('injected')
    return 'APPLIED'


def state(db):
    tables=('world_session','scheduled_event','command_receipt','domain_fact','causal_link','asset_capacity_contribution','incident','asset_incident_impact','crisis_state','publication','information_claim','actor_observation','memory','character_psychology','character_trait_state','character_appraisal_receipt','commitment','task','task_outcome')
    return {t:sorted(db.execute(f'SELECT * FROM "{t}"').fetchall(),key=repr) for t in tables}


def run_slice(path,failures):
    seed(path); db=connect(path); c=Checks()
    try:
        c.reject('early dispatch',lambda:dispatch(db,'Disrupt'))
        c.reject('cannot skip due work',lambda:advance(db,21,'OWNER_EXECUTION'))
        for kind in STAGES:
            _,tick,phase,_,_=STAGES[kind]
            advance(db,tick,phase)
            if failures:
                before=state(db)
                c.reject('rollback '+kind,lambda:dispatch(db,kind,True),(RuntimeError,))
                c.ok('no partial effects '+kind,state(db)==before)
                db.close(); db=connect(path)
                c.ok('durable rollback '+kind,state(db)==before)
            c.ok('applied '+kind,dispatch(db,kind)=='APPLIED')
            before=state(db)
            db.close(); db=connect(path)
            c.ok('durable commit '+kind,state(db)==before)
            c.ok('replay '+kind,dispatch(db,kind)=='REPLAY' and state(db)==before)
            if kind=='Report':
                c.reject('unexposed actor cannot appraise',lambda:appraisal(db,'b','obs'))
                if failures:
                    before=state(db)
                    c.reject('appraisal rollback',lambda:appraisal(db,'a','obs',True),(RuntimeError,))
                    c.ok('appraisal atomic rollback',state(db)==before)
                c.ok('observed stress appraised',appraisal(db,'a','obs')=='APPLIED')
                c.ok('appraisal replay',appraisal(db,'a','obs')=='REPLAY')
        c.ok('physical history 100/70/100',[cap(db,t) for t in (19,20,22)]==[100,70,100])
        c.ok('crisis resolved',db.execute("SELECT status FROM crisis_state").fetchone()==('RESOLVED',))
        c.ok('budget reserved not fictitious payment',db.execute("SELECT amount,status FROM commitment").fetchone()==('40.00','RESERVED') and db.execute("SELECT count(*) FROM posting").fetchone()==(0,))
        c.ok('repair outcome bound to fact',db.execute("SELECT proof_fact_fact_id FROM task_outcome").fetchone()==('f-Repair',))
        c.ok('only exposed actor changed',db.execute("SELECT character_id,stress FROM character_psychology ORDER BY character_id").fetchall()==[('a',55),('b',50)])
        c.ok('traits unchanged',db.execute("SELECT count(*) FROM character_trait_state WHERE value=50").fetchone()==(10,))
        c.ok('all four scheduled stages complete',db.execute("SELECT count(*) FROM scheduled_event WHERE status='COMPLETED'").fetchone()==(4,))
        c.ok('all causal links forward',db.execute("""SELECT count(*) FROM causal_link l JOIN domain_fact a ON a.world_id=l.world_id AND a.fact_id=l.cause_ref
          JOIN domain_fact b ON b.world_id=l.world_id AND b.fact_id=l.effect_ref WHERE a.commit_sequence>=b.commit_sequence""").fetchone()==(0,))
        c.ok('foreign keys intact',not db.execute('PRAGMA foreign_key_check').fetchall())
        return state(db),c.items
    finally: db.close()


def integration():
    with tempfile.TemporaryDirectory() as tmp:
        a,checks=run_slice(Path(tmp)/'interrupted.sqlite',True)
        b,_=run_slice(Path(tmp)/'clean.sqlite',False)
        c=Checks()
        c.ok('clean and interrupted runs identical',a==b)
        return checks+c.items


def concurrency():
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'race.sqlite'; seed(path)
        db=connect(path)
        advance(db,20,'OWNER_EXECUTION'); db.close()
        barrier=Barrier(2)
        def worker(_):
            conn=connect(path)
            try:
                barrier.wait(timeout=10)
                return dispatch(conn,'Disrupt')
            finally: conn.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            result=list(pool.map(worker,range(2)))
        db=connect(path); c=Checks()
        try:
            c.ok('concurrent dispatch exactly one apply',sorted(result)==['APPLIED','REPLAY'])
            c.ok('one physical loss',cap(db,20)==70)
            c.ok('one incident',db.execute('SELECT count(*) FROM incident').fetchone()==(1,))
            c.ok('one receipt for command',db.execute("SELECT count(*) FROM command_receipt WHERE command_id='c-Disrupt'").fetchone()==(1,))
            c.ok('one follow-on schedule',db.execute("SELECT count(*) FROM scheduled_event WHERE command_kind='Report'").fetchone()==(1,))
            c.ok('no FK violations',not db.execute('PRAGMA foreign_key_check').fetchall())
            return c.items
        finally: db.close()


if __name__=='__main__':
    lanes={'integration':integration,'concurrency':concurrency}
    p=argparse.ArgumentParser()
    p.add_argument('--lot',choices=(*lanes,'all'),default='all')
    arg=p.parse_args()
    selected=list(lanes) if arg.lot=='all' else [arg.lot]
    with ThreadPoolExecutor(max_workers=len(selected)) as pool:
        results=dict(zip(selected,pool.map(lambda name:lanes[name](),selected)))
    print(json.dumps({'sqlite':sqlite3.sqlite_version,'schema_sha256':[hashlib.sha256(s.encode()).hexdigest() for s in scripts(ROOT)],
       'lots':{k:{'checks':len(v),'results':v} for k,v in results.items()},'total':sum(map(len,results.values())),
       'status':'BOUNDED_VERTICAL_SLICE','limits':'Scripted test policy; no production API/UI, real budget payment, generic authority, full restoration or performance claim.'},indent=2))
