"""CL succession research: final judicial restriction, explicit vacancy, bounded
interim appointment. Configured order of successors is fictional and trusted."""
from dataclasses import dataclass
from runtime_reference import require,Rejected,canonical,fingerprint
from legal_reference import resolve,eligible
from justice_reference import tick,gate,deny

@dataclass(frozen=True)
class Plan:
    country:str
    office:str
    version:str
    jurisdiction:str
    rule:str
    rule_version:str
    successors:tuple

def init(db):
    require(not db.in_transaction,'initialize before transaction')
    db.executescript("""
    CREATE TABLE IF NOT EXISTS cl_vacancy(world TEXT,mandate TEXT,case_id TEXT NOT NULL,rule TEXT NOT NULL,version TEXT NOT NULL,fact TEXT NOT NULL,PRIMARY KEY(world,mandate),UNIQUE(world,fact),FOREIGN KEY(world,mandate) REFERENCES mandate(world_id,mandate_id),FOREIGN KEY(world,case_id) REFERENCES ja_disqualification(world,id),FOREIGN KEY(world,rule,version) REFERENCES rule_version(world_id,rule_id,version),FOREIGN KEY(world,fact) REFERENCES domain_fact(world_id,fact_id));
    CREATE TABLE IF NOT EXISTS cl_interim(world TEXT,previous TEXT,mandate TEXT NOT NULL,rule TEXT NOT NULL,version TEXT NOT NULL,fact TEXT NOT NULL,PRIMARY KEY(world,previous),UNIQUE(world,mandate),UNIQUE(world,fact),FOREIGN KEY(world,previous) REFERENCES cl_vacancy(world,mandate),FOREIGN KEY(world,mandate) REFERENCES mandate(world_id,mandate_id),FOREIGN KEY(world,rule,version) REFERENCES rule_version(world_id,rule_id,version),FOREIGN KEY(world,fact) REFERENCES domain_fact(world_id,fact_id));
    """)
def fact(db,w,mid,status,event,related,now,rule,version):
    fid='cl-continuity-'+fingerprint([w,mid,event,related])
    payload=canonical(dict(event=event,mandate=mid,related=related,status=status,effective=now,recorded=now))
    seq=db.execute('SELECT coalesce(max(commit_sequence),0)+1 FROM domain_fact WHERE world_id=?',(w,)).fetchone()[0]
    db.execute("INSERT INTO domain_fact VALUES(?,?,'CL',?,?,?,?,?,?)",(w,fid,payload,now,now,rule,version,seq))
    return fid
def history(db,w,mid,status,now,fid):
    db.execute('INSERT INTO mandate_status_history VALUES(?,?,?,?,?,?,?)',(w,mid,fid,now,now,status,fid))
def target(db,w,mid):
    row=db.execute("""SELECT m.character_038_character_id,m.office_definition_039_office_id,m.office_definition_039_version,m.jurisdiction_040_jurisdiction_id,j.world_country_036_country_instance_id,m.valid_interval_from,m.valid_interval_to,m.status FROM mandate m JOIN jurisdiction j ON j.world_id=m.world_id AND j.jurisdiction_id=m.jurisdiction_040_jurisdiction_id WHERE m.world_id=? AND m.mandate_id=?""",(w,mid)).fetchone()
    deny(row,'UNKNOWN_MANDATE')
    return row
def vacate(db,a,w,mid,case,q):
    now=tick(db,w)
    actor,office,edition,jur,country,start,end,status=target(db,w,mid)
    gate(db,a,w,q,'VACATE',(country,q.territory))
    deny(q.jurisdiction==jur and q.actor!=actor,'VACANCY_SCOPE')
    old=db.execute('SELECT case_id FROM cl_vacancy WHERE world=? AND mandate=?',(w,mid)).fetchone()
    if old:
        deny(old==(case,),'VACANCY_CONFLICT');return False
    deny(status=='ACTIVE' and start<=now and (end is None or now<end) and a.effective_status(db,w,mid,now)=='ACTIVE','NO_ACTIVE_MANDATE')
    deny(db.execute("""SELECT 1 FROM ja_disqualification d JOIN judgment j ON j.world_id=d.world AND j.case_file_083_review_id=d.id AND j.version='2' WHERE d.world=? AND d.id=? AND d.actor=? AND d.country=? AND d.start<=? AND d.end>? AND j.status='DISQUALIFY' AND j.effective_at<=d.start""",(w,case,actor,country,now,now)).fetchone(),'NO_FINAL_RESTRICTION')
    rule,version,value=resolve(db,w,country,'office_vacancy_on_disqualification',now)
    deny(value==1,'VACANCY_NOT_AUTHORIZED')
    deny(not db.execute('SELECT 1 FROM mandate_status_history WHERE world_id=? AND mandate_id=? AND effective_at=? AND recorded_at=?',(w,mid,now,now)).fetchone(),'AMBIGUOUS_HISTORY')
    fid=fact(db,w,mid,'ENDED','JA_OFFICE_VACANCY',case,now,rule,version)
    db.execute('INSERT INTO cl_vacancy VALUES(?,?,?,?,?,?)',(w,mid,case,rule,version,fid))
    history(db,w,mid,'ENDED',now,fid)
    db.execute("UPDATE mandate SET status='ENDED' WHERE world_id=? AND mandate_id=?",(w,mid))
    return True
def appoint_interim(db,a,w,previous,mid,q,plan):
    now=tick(db,w)
    actor,office,edition,jur,country,start,end,status=target(db,w,previous)
    gate(db,a,w,q,'APPOINT_INTERIM',(country,q.territory))
    deny(q.jurisdiction==jur and (plan.country,plan.office,plan.version,plan.jurisdiction)==(country,office,edition,jur),'SUCCESSION_SCOPE')
    old=db.execute('SELECT mandate FROM cl_interim WHERE world=? AND previous=?',(w,previous)).fetchone()
    if old:
        deny(old==(mid,),'SUCCESSION_CONFLICT');return False
    deny(status=='ENDED' and db.execute('SELECT 1 FROM cl_vacancy WHERE world=? AND mandate=?',(w,previous)).fetchone(),'NO_VACANCY')
    rule,version,duration=resolve(db,w,country,'interim_term',now)
    deny((rule,version)==(plan.rule,plan.rule_version) and plan.successors and len(set(plan.successors))==len(plan.successors),'UNQUALIFIED_SUCCESSION_PLAN')
    limit=min(now+duration,end) if end is not None else now+duration
    deny(limit>now,'TERM_ENDED')
    deny(db.execute("SELECT 1 FROM office_definition WHERE world_id=? AND office_id=? AND version=? AND world_country_035_country_instance_id=? AND valid_interval_from<=? AND (valid_interval_to IS NULL OR valid_interval_to>=?)",(w,office,edition,country,now,limit)).fetchone(),'OFFICE_INACTIVE')
    deny(not db.execute("""SELECT 1 FROM mandate WHERE world_id=? AND office_definition_039_office_id=? AND office_definition_039_version=? AND jurisdiction_040_jurisdiction_id=? AND status IN ('ACTIVE','SUSPENDED','PENDING') AND valid_interval_from<? AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(w,office,edition,jur,limit,now)).fetchone(),'OFFICE_OCCUPIED')
    successor=None
    for candidate in plan.successors:
        if candidate in (actor,q.actor) or not eligible(db,w,country,candidate,now):continue
        if not db.execute("SELECT 1 FROM character WHERE world_id=? AND character_id=? AND life_status='ALIVE'",(w,candidate)).fetchone():continue
        if db.execute("""SELECT 1 FROM mandate WHERE world_id=? AND character_038_character_id=? AND status IN ('ACTIVE','PENDING','SUSPENDED') AND valid_interval_from<? AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(w,candidate,limit,now)).fetchone():continue
        successor=candidate;break
    deny(successor,'NO_ELIGIBLE_SUCCESSOR')
    db.execute("INSERT INTO mandate VALUES(?,?,?,?,'ACTIVE',?,?,?, ?,NULL,NULL)",(w,mid,now,limit,successor,office,edition,jur))
    fid=fact(db,w,mid,'ACTIVE','CL_INTERIM_APPOINTMENT',previous,now,rule,version)
    db.execute('INSERT INTO cl_interim VALUES(?,?,?,?,?,?)',(w,previous,mid,rule,version,fid))
    history(db,w,mid,'ACTIVE',now,fid)
    return True
