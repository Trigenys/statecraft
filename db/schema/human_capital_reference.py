"""Research-only named human capital and internal mobility; no national legal age rules."""
from dataclasses import dataclass
from qualify_economic_reference import balance,entry
from runtime_reference import require,Rejected,Envelope

DDL="""
CREATE TABLE r03_age_profile(
 world_id TEXT NOT NULL, actor TEXT NOT NULL, age_at_origin INTEGER NOT NULL CHECK(age_at_origin BETWEEN 0 AND 120),
 origin_tick INTEGER NOT NULL CHECK(origin_tick>=0),
 PRIMARY KEY(world_id,actor), FOREIGN KEY(world_id,actor) REFERENCES r03_worker(world_id,actor)
) STRICT;
CREATE TABLE r03_training(
 world_id TEXT NOT NULL, enrollment_id TEXT NOT NULL, actor TEXT NOT NULL, course_id TEXT NOT NULL,
 started INTEGER NOT NULL, due INTEGER NOT NULL, gain INTEGER NOT NULL CHECK(gain>0),
 tuition INTEGER NOT NULL CHECK(tuition>0), status TEXT NOT NULL CHECK(status IN ('ACTIVE','COMPLETED','CANCELLED')),
 PRIMARY KEY(world_id,enrollment_id), FOREIGN KEY(world_id,actor) REFERENCES r03_worker(world_id,actor),
 CHECK(due>started)
) STRICT;
CREATE UNIQUE INDEX r03_training_active ON r03_training(world_id,actor) WHERE status='ACTIVE';
CREATE TABLE r03_named_move(
 world_id TEXT NOT NULL, flow_id TEXT NOT NULL, actor TEXT NOT NULL,
 PRIMARY KEY(world_id,flow_id),
 FOREIGN KEY(world_id,flow_id) REFERENCES demographic_flow(world_id,flow_id),
 FOREIGN KEY(world_id,actor) REFERENCES r03_worker(world_id,actor)
) STRICT;
"""

@dataclass(frozen=True)
class Course:
    id:str
    duration:int
    tuition:int
    gain:int

def deny(ok,reason):
    if not ok: raise Rejected(reason)

def install(kernel,courses,ticks_per_year=1,retirement_age=65,move_cost=50):
    specs={c.id:c for c in courses}
    require(len(specs)==len(courses) and all(type(c.id) is str and c.id and all(type(v) is int and v>0 for v in (c.duration,c.tuition,c.gain)) and c.gain<=100 for c in courses),'invalid course')
    require(type(ticks_per_year) is int and ticks_per_year>0 and type(retirement_age) is int and 18<=retirement_age<=120 and type(move_cost) is int and move_cost>0,'invalid lifecycle settings')
    def scope(e): deny(e.world=='w','FIXTURE_WORLD_ONLY')
    def text_fields(p,keys): return set(p)==set(keys) and all(type(v) is str and v for v in p.values())
    def worker(db,actor,tick):
        row=db.execute("""SELECT w.account,w.skill,w.territory FROM r03_worker w
          JOIN character c ON c.world_id=w.world_id AND c.character_id=w.actor AND c.life_status='ALIVE'
          JOIN account a ON a.world_id=w.world_id AND a.account_id=w.account AND a.status='OPEN' AND a.currency='TEST'
          JOIN account_owner o ON o.world_id=a.world_id AND o.owner_id=a.account_owner_owner_id
          AND o.owner_kind='CHARACTER' AND o.alt_character_character_id=w.actor
          WHERE w.world_id='w' AND w.actor=? AND NOT EXISTS (SELECT 1 FROM r03_retirement r
          WHERE r.world_id=w.world_id AND r.actor=w.actor AND r.retired_at<=?)""",(actor,tick)).fetchone()
        deny(row,'WORKER_UNAVAILABLE')
        return row
    def age(db,actor,tick):
        row=db.execute("SELECT age_at_origin,origin_tick FROM r03_age_profile WHERE world_id='w' AND actor=?",(actor,)).fetchone()
        deny(row and tick>=row[1],'AGE_NOT_QUALIFIED')
        return row[0]+(tick-row[1])//ticks_per_year
    def jobs(db,actor,tick):
        return db.execute("""SELECT employment_id,valid_interval_from FROM employment_contract WHERE world_id='w'
          AND character_111_character_id=? AND status='TEST_ACTIVE' AND valid_interval_from<=?
          AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(actor,tick,tick)).fetchall()
    def start(db,e,k):
        scope(e); actor=e.payload['actor']; c=specs[e.payload['course']]
        account,skill,_=worker(db,actor,e.tick)
        deny(age(db,actor,e.tick)<retirement_age,'RETIREMENT_AGE')
        deny(skill<100 and not jobs(db,actor,e.tick),'NOT_ELIGIBLE_FOR_TRAINING')
        deny(not db.execute("SELECT 1 FROM r03_training WHERE world_id='w' AND actor=? AND status='ACTIVE'",(actor,)).fetchone(),'ALREADY_ENROLLED')
        deny(balance(db,account)>=c.tuition,'TUITION_LIQUIDITY')
        entry(db,e.command,[(account,'CREDIT',c.tuition),('external','DEBIT',c.tuition)],tick=e.tick)
        db.execute("INSERT INTO r03_training VALUES('w',?,?,?,?,?,?,?,'ACTIVE')",(e.command,actor,c.id,e.tick,e.tick+c.duration,c.gain,c.tuition))
        sid='complete-'+e.command
        k.enqueue(db,Envelope('w',sid,sid,'PD','CompleteTraining','1',e.tick+c.duration,'DUE_AUTHORITY',0,None,{'enrollment':e.command}))
    def complete(db,e,k):
        scope(e)
        row=db.execute("SELECT actor,course_id,due,gain,tuition,status FROM r03_training WHERE world_id='w' AND enrollment_id=?",(e.payload['enrollment'],)).fetchone()
        deny(row and row[5]=='ACTIVE' and row[2]==e.tick,'TRAINING_NOT_DUE')
        actor,course,_,gain,tuition,_=row
        c=specs.get(course); deny(c and (gain,tuition)==(c.gain,c.tuition),'TRAINING_TERMS_MISMATCH')
        if db.execute("SELECT 1 FROM r03_retirement WHERE world_id='w' AND actor=? AND retired_at<=?",(actor,e.tick)).fetchone() or age(db,actor,e.tick)>=retirement_age:
            db.execute("UPDATE r03_training SET status='CANCELLED' WHERE world_id='w' AND enrollment_id=?",(e.payload['enrollment'],))
            return
        _,skill,_=worker(db,actor,e.tick)
        db.execute("UPDATE r03_worker SET skill=? WHERE world_id='w' AND actor=?",(min(100,skill+gain),actor))
        db.execute("UPDATE r03_training SET status='COMPLETED' WHERE world_id='w' AND enrollment_id=?",(e.payload['enrollment'],))
    def move(db,e,k):
        scope(e); actor=e.payload['actor']; dest=e.payload['destination']
        account,_,place=worker(db,actor,e.tick)
        deny(age(db,actor,e.tick)<retirement_age and not jobs(db,actor,e.tick),'MOBILITY_NOT_ELIGIBLE')
        deny(not db.execute("SELECT 1 FROM r03_training WHERE world_id='w' AND actor=? AND status='ACTIVE'",(actor,)).fetchone(),'TRAINING_IN_PROGRESS')
        rows=db.execute("""SELECT m.membership_period_id,c.cohort_id,c.total,c.territory_territory_id,
          c.world_country_014_country_instance_id,c.territory_pack_id,c.territory_version
          FROM cohort_membership m JOIN cohort c ON c.world_id=m.world_id AND c.cohort_id=m.cohort_018_cohort_id
          WHERE m.world_id='w' AND m.character_id=? AND m.valid_interval_from<? AND
          (m.valid_interval_to IS NULL OR m.valid_interval_to>?)""",(actor,e.tick,e.tick)).fetchall()
        deny(len(rows)==1 and rows[0][3]==place,'RESIDENCE_NOT_UNIQUE')
        mid,origin,total,_,country,pack,version=rows[0]
        target=db.execute("""SELECT total,territory_territory_id,world_country_014_country_instance_id,
          territory_pack_id,territory_version FROM cohort WHERE world_id='w' AND cohort_id=?""",(dest,)).fetchone()
        deny(target and dest!=origin and target[1]!=place and target[2:]==(country,pack,version),'INVALID_DESTINATION')
        deny(db.execute("SELECT 1 FROM world_country WHERE world_id='w' AND country_instance_id=? AND status='ACTIVE' AND country_pack_manifest_002_pack_id=? AND country_pack_manifest_002_version=?",(country,pack,version)).fetchone(),'COUNTRY_PACK_MISMATCH')
        deny(total>0 and balance(db,account)>=move_cost,'MOBILITY_LIQUIDITY_OR_POPULATION')
        before=total+target[0]
        entry(db,e.command,[(account,'CREDIT',move_cost),('external','DEBIT',move_cost)],tick=e.tick)
        db.execute("UPDATE cohort_membership SET valid_interval_to=? WHERE world_id='w' AND character_id=? AND membership_period_id=?",(e.tick,actor,mid))
        db.execute("INSERT INTO cohort_membership VALUES('w',?,?,?,NULL,?)",(actor,e.command,e.tick,dest))
        db.execute("UPDATE cohort SET total=total-1 WHERE world_id='w' AND cohort_id=?",(origin,))
        db.execute("UPDATE cohort SET total=total+1 WHERE world_id='w' AND cohort_id=?",(dest,))
        db.execute("UPDATE r03_worker SET territory=? WHERE world_id='w' AND actor=?",(target[1],actor))
        db.execute("INSERT INTO demographic_flow VALUES('w',?,'INTERNAL_MOVE',1,?,?,?)",(e.command,e.tick,origin,dest))
        db.execute("INSERT INTO r03_named_move VALUES('w',?,?)",(e.command,actor))
        require(db.execute("SELECT sum(total) FROM cohort WHERE world_id='w' AND cohort_id IN (?,?)",(origin,dest)).fetchone()==(before,),'population not conserved')
        for cohort in (origin,dest):
            total,named=db.execute("""SELECT c.total,(SELECT count(DISTINCT m.character_id) FROM cohort_membership m
              WHERE m.world_id=c.world_id AND m.cohort_018_cohort_id=c.cohort_id AND m.valid_interval_from<=?
              AND (m.valid_interval_to IS NULL OR m.valid_interval_to>?)) FROM cohort c WHERE c.world_id='w' AND c.cohort_id=?""",(e.tick,e.tick,cohort)).fetchone()
            require(total>=named,'named population exceeds cohort')
    def retire(db,e,k):
        scope(e); actor=e.payload['actor']; worker(db,actor,e.tick)
        deny(age(db,actor,e.tick)>=retirement_age,'NOT_RETIREMENT_AGE')
        for id,start in jobs(db,actor,e.tick):
            deny(start<e.tick,'SAME_TICK_CONTRACT')
            db.execute("UPDATE employment_contract SET status='TEST_ENDED',valid_interval_to=? WHERE world_id='w' AND employment_id=?",(e.tick,id))
        db.execute("INSERT INTO r03_retirement VALUES('w',?,?)",(actor,e.tick))
    for kind,validator,handler in [('StartTraining',lambda p:text_fields(p,('actor','course')) and p['course'] in specs,start),
      ('CompleteTraining',lambda p:text_fields(p,('enrollment',)),complete),
      ('MoveWorker',lambda p:text_fields(p,('actor','destination')),move),
      ('RetireWorker',lambda p:text_fields(p,('actor',)),retire)]:
        kernel.registry.register('PD',kind,'1',validator,handler)
