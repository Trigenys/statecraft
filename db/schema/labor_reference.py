"""Named-worker matching and piece-work payroll, bounded R03 research.
Uses real EE/PF tables; missing skills/preferences/terms kept in research tables.
"""
from dataclasses import dataclass
from qualify_economic_reference import amount
from runtime_reference import require,Rejected
from qualify_transactions import cents

DDL="""
CREATE TABLE r03_worker(
 world_id TEXT NOT NULL, actor TEXT NOT NULL, account TEXT NOT NULL, skill INTEGER NOT NULL,
 territory TEXT NOT NULL, minimum_wage INTEGER NOT NULL, units INTEGER NOT NULL CHECK(units>0),
 PRIMARY KEY(world_id,actor), UNIQUE(world_id,account),
 FOREIGN KEY(world_id,actor) REFERENCES character(world_id,character_id),
 FOREIGN KEY(world_id,account) REFERENCES account(world_id,account_id),
 CHECK(skill BETWEEN 0 AND 100), CHECK(minimum_wage>0)
) STRICT;
CREATE TABLE r03_retirement(
 world_id TEXT NOT NULL, actor TEXT NOT NULL, retired_at INTEGER NOT NULL CHECK(retired_at>=0),
 PRIMARY KEY(world_id,actor),
 FOREIGN KEY(world_id,actor) REFERENCES r03_worker(world_id,actor)
) STRICT;
CREATE TABLE r03_job_terms(
 world_id TEXT NOT NULL, employment_id TEXT NOT NULL, wage INTEGER NOT NULL CHECK(wage>0),
 units INTEGER NOT NULL CHECK(units>0),
 PRIMARY KEY(world_id,employment_id),
 FOREIGN KEY(world_id,employment_id) REFERENCES employment_contract(world_id,employment_id)
) STRICT;
"""
@dataclass(frozen=True)
class Vacancy:
    firm:str
    skill:int
    slots:int

def deny(ok,reason):
    if not ok: raise Rejected(reason)

def install(kernel,vacancies,preferences):
    specs={v.firm:v for v in vacancies}
    require(len(specs)==len(vacancies) and all(type(v.skill) is int and 0<=v.skill<=100 and type(v.slots) is int and v.slots>0 for v in vacancies),'invalid vacancies')
    require(all(set(choices)<=set(specs) for choices in preferences.values()),'unknown preferred firm')
    def live(db,tick):
        return db.execute("""SELECT employment_id,enterprise_109_enterprise_id,character_111_character_id
            FROM employment_contract WHERE world_id='w' AND status='TEST_ACTIVE'
            AND valid_interval_from<=? AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(tick,tick)).fetchall()
    def match(db,e,k):
        deny(e.world=='w','FIXTURE_WORLD_ONLY')
        current=live(db,e.tick)
        employed={actor for _,_,actor in current}
        used={f:sum(1 for _,firm,_ in current if firm==f) for f in specs}
        offers=[]
        for firm,v in specs.items():
            row=db.execute("""SELECT f.wage,e.territory_territory_id FROM r03_firm_plan f JOIN enterprise e
             ON e.world_id=f.world_id AND e.enterprise_id=f.enterprise_id WHERE f.world_id='w' AND f.enterprise_id=?
             AND f.effective_at<=? AND e.status='TEST_ACTIVE'""",(firm,e.tick)).fetchone()
            if row and row[0]>0: offers.append((firm,row[0],row[1],v))
        workers=db.execute("""SELECT w.actor,w.account,w.skill,w.territory,w.minimum_wage,w.units FROM r03_worker w
         JOIN character c ON c.world_id=w.world_id AND c.character_id=w.actor AND c.life_status='ALIVE'
         JOIN account a ON a.world_id=w.world_id AND a.account_id=w.account AND a.status='OPEN' AND a.currency='TEST'
         JOIN account_owner o ON o.world_id=a.world_id AND o.owner_id=a.account_owner_owner_id
         AND o.owner_kind='CHARACTER' AND o.alt_character_character_id=w.actor
         WHERE w.world_id='w' AND NOT EXISTS (SELECT 1 FROM r03_retirement r WHERE r.world_id=w.world_id AND r.actor=w.actor AND r.retired_at<=?) ORDER BY w.skill DESC,w.actor""",(e.tick,)).fetchall()
        for actor,account,skill,territory,minimum,units in workers:
            if actor in employed: continue
            suitable=[(firm,wage) for firm,wage,place,v in offers if used[firm]<v.slots and skill>=v.skill
                      and wage>=minimum and territory==place and firm in preferences.get(actor,())]
            if not suitable: continue
            firm,wage=sorted(suitable,key=lambda x:(-x[1],x[0]))[0]
            eid=e.command+'-'+actor
            db.execute("INSERT INTO employment_contract VALUES('w',?,?,NULL,'TEST_ACTIVE','1',?,NULL,?)",(eid,e.tick,firm,actor))
            db.execute("INSERT INTO r03_job_terms VALUES('w',?,?,?)",(eid,wage,units))
            employed.add(actor); used[firm]+=1
    def end(db,e,k):
        deny(e.world=='w','FIXTURE_WORLD_ONLY')
        id=e.payload['employment']
        row=db.execute("SELECT valid_interval_from,status FROM employment_contract WHERE world_id='w' AND employment_id=?",(id,)).fetchone()
        deny(row and row[1]=='TEST_ACTIVE' and row[0]<e.tick,'NO_TERMINABLE_CONTRACT')
        db.execute("UPDATE employment_contract SET status='TEST_ENDED',valid_interval_to=? WHERE world_id='w' AND employment_id=?",(e.tick,id))
    kernel.registry.register('EE','MatchLabor','1',lambda p:p=={},match)
    kernel.registry.register('EE','EndEmployment','1',lambda p:set(p)=={'employment'} and type(p['employment']) is str and bool(p['employment']),end)

def allocations(db,tick,firms):
    result={f.id:[] for f in firms}; specs={f.id:f for f in firms}; seen=set()
    rows=db.execute("""SELECT e.enterprise_109_enterprise_id,w.account,t.units,t.wage,e.character_111_character_id
       FROM employment_contract e JOIN r03_job_terms t ON t.world_id=e.world_id AND t.employment_id=e.employment_id
       JOIN r03_worker w ON w.world_id=e.world_id AND w.actor=e.character_111_character_id
       JOIN character c ON c.world_id=w.world_id AND c.character_id=w.actor AND c.life_status='ALIVE'
       JOIN account a ON a.world_id=w.world_id AND a.account_id=w.account AND a.status='OPEN' AND a.currency='TEST'
       JOIN account_owner o ON o.world_id=a.world_id AND o.owner_id=a.account_owner_owner_id
       AND o.owner_kind='CHARACTER' AND o.alt_character_character_id=w.actor
       WHERE e.world_id='w' AND e.status='TEST_ACTIVE' AND e.valid_interval_from<=?
       AND (e.valid_interval_to IS NULL OR e.valid_interval_to>?) AND NOT EXISTS (SELECT 1 FROM r03_retirement r WHERE r.world_id=w.world_id AND r.actor=w.actor AND r.retired_at<=?) ORDER BY e.employment_id""",(tick,tick,tick)).fetchall()
    for firm,account,units,wage,actor in rows:
        require(actor not in seen,'double employment')
        seen.add(actor)
        if firm not in specs or not specs[firm].active: continue
        require(specs[firm].wage==wage,'contract wage mismatch')
        result[firm].append((account,units))
    return result

def payroll(db,e,result):
    # The market already posted cash; bind each actual piece-work payment to its contract.
    for f in result['flows']:
        if f['kind']!='WAGE': continue
        row=db.execute("""SELECT e.employment_id,t.wage,t.units FROM employment_contract e JOIN r03_job_terms t
          ON t.world_id=e.world_id AND t.employment_id=e.employment_id JOIN r03_worker w
          ON w.world_id=e.world_id AND w.actor=e.character_111_character_id
          WHERE e.world_id='w' AND e.enterprise_109_enterprise_id=? AND w.account=? AND e.status='TEST_ACTIVE'
          AND e.valid_interval_from<=? AND (e.valid_interval_to IS NULL OR e.valid_interval_to>?)""",
          (f['payer'],f['payee'],e.tick,e.tick)).fetchall()
        require(len(row)==1,'missing or ambiguous employment')
        contract,wage,units=row[0]
        require(f['amount']%wage==0 and 0<f['amount']//wage<=units,'invalid worked units')
        oid=e.command+'-wage-'+contract
        value=amount(f['amount']); jid=e.command+'-'+f['id']
        db.execute("INSERT INTO wage_obligation VALUES('w',?, ?,?,'TEST',?)",(oid,str(e.tick),value,contract))
        db.execute("INSERT INTO financial_obligation VALUES('w',?,?,'TEST',?,'SETTLED',NULL)",(oid,value,e.tick))
        db.execute("INSERT INTO obligation_source VALUES('w',?,'primary','WAGE_OBLIGATION','PRIMARY',NULL,NULL,NULL,?,NULL,NULL,NULL)",(oid,oid))
        db.execute("INSERT INTO payment_allocation VALUES('w',?,?,'TEST',?,?)",('alloc-'+oid,value,oid,jid))

def indicators(db,tick):
    # Named jobseekers only; a dormant employer's contract is not counted as active work.
    workforce=db.execute("""SELECT count(*) FROM r03_worker w JOIN character c ON c.world_id=w.world_id
      AND c.character_id=w.actor WHERE w.world_id='w' AND c.life_status='ALIVE' AND NOT EXISTS (SELECT 1 FROM r03_retirement r WHERE r.world_id=w.world_id AND r.actor=w.actor AND r.retired_at<=?)""",(tick,)).fetchone()[0]
    employed=db.execute("""SELECT count(DISTINCT e.character_111_character_id) FROM employment_contract e
      JOIN enterprise f ON f.world_id=e.world_id AND f.enterprise_id=e.enterprise_109_enterprise_id
      JOIN r03_worker w ON w.world_id=e.world_id AND w.actor=e.character_111_character_id
      JOIN character c ON c.world_id=w.world_id AND c.character_id=w.actor AND c.life_status='ALIVE'
      WHERE e.world_id='w' AND e.status='TEST_ACTIVE' AND f.status='TEST_ACTIVE'
      AND e.valid_interval_from<=? AND (e.valid_interval_to IS NULL OR e.valid_interval_to>?) AND NOT EXISTS (SELECT 1 FROM r03_retirement r WHERE r.world_id=w.world_id AND r.actor=w.actor AND r.retired_at<=?)""",(tick,tick,tick)).fetchone()[0]
    require(employed<=workforce,'employment overflow')
    return {'workforce':workforce,'employed':employed,'unemployed':workforce-employed}
