"""Research-only competitive grants and temporary targeted turnover-tax relief.
Separate typed research tables for missing grant concepts; existing PF ledger is authoritative.
No production migrations or national law.
"""
from dataclasses import dataclass
from qualify_economic_reference import balance,entry,amount
from qualify_transactions import cents
from runtime_reference import require,Rejected

DDL="""
CREATE TABLE r03_call(
 world_id TEXT NOT NULL, call_id TEXT NOT NULL, sector TEXT NOT NULL, territory TEXT NOT NULL,
 opens INTEGER NOT NULL, closes INTEGER NOT NULL, budget INTEGER NOT NULL CHECK(budget>0),
 act_id TEXT NOT NULL, act_version TEXT NOT NULL, appropriation_id TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('OPEN','SELECTED')),
 PRIMARY KEY(world_id,call_id),
 FOREIGN KEY(world_id,act_id,act_version) REFERENCES enacted_act(world_id,act_id,version),
 FOREIGN KEY(world_id,appropriation_id) REFERENCES appropriation(world_id,appropriation_id),
 CHECK(opens<closes)
) STRICT;
CREATE TABLE r03_application(
 world_id TEXT NOT NULL, call_id TEXT NOT NULL, enterprise_id TEXT NOT NULL, submitted INTEGER NOT NULL,
 score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100), requested INTEGER NOT NULL CHECK(requested>0),
 status TEXT NOT NULL CHECK(status IN ('SUBMITTED','AWARDED','UNFUNDED')),
 PRIMARY KEY(world_id,call_id,enterprise_id),
 FOREIGN KEY(world_id,call_id) REFERENCES r03_call(world_id,call_id),
 FOREIGN KEY(world_id,enterprise_id) REFERENCES enterprise(world_id,enterprise_id)
) STRICT;
CREATE TABLE r03_award(
 world_id TEXT NOT NULL, call_id TEXT NOT NULL, enterprise_id TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount>0),
 commitment_id TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('AWARDED','VERIFIED','PAID')),
 verified_at INTEGER, journal_id TEXT,
 PRIMARY KEY(world_id,call_id,enterprise_id),
 UNIQUE(world_id,commitment_id), UNIQUE(world_id,journal_id),
 FOREIGN KEY(world_id,call_id,enterprise_id) REFERENCES r03_application(world_id,call_id,enterprise_id),
 FOREIGN KEY(world_id,commitment_id) REFERENCES commitment(world_id,commitment_id),
 FOREIGN KEY(world_id,journal_id) REFERENCES journal_entry(world_id,journal_entry_id),
 CHECK((status='AWARDED' AND verified_at IS NULL AND journal_id IS NULL) OR
       (status='VERIFIED' AND verified_at IS NOT NULL AND journal_id IS NULL) OR
       (status='PAID' AND verified_at IS NOT NULL AND journal_id IS NOT NULL))
) STRICT;
CREATE TABLE r03_tax_relief(
 world_id TEXT NOT NULL, relief_id TEXT NOT NULL, sector TEXT NOT NULL, territory TEXT NOT NULL,
 starts INTEGER NOT NULL, ends INTEGER NOT NULL, rate INTEGER NOT NULL CHECK(rate BETWEEN 0 AND 10000),
 act_id TEXT NOT NULL, act_version TEXT NOT NULL,
 PRIMARY KEY(world_id,relief_id), CHECK(starts<ends),
 FOREIGN KEY(world_id,act_id,act_version) REFERENCES enacted_act(world_id,act_id,version)
) STRICT;
"""

@dataclass(frozen=True)
class Applicant:
    enterprise:str
    account:str
    sector:str
    score:int
    requested:int
    ready:int

@dataclass(frozen=True)
class Call:
    id:str
    sector:str
    territory:str
    opens:int
    closes:int
    budget:int
    act:str
    appropriation:str

def deny(ok,reason):
    if not ok: raise Rejected(reason)

def install(kernel,call,applicants):
    registry={a.enterprise:a for a in applicants}
    require(len(registry)==len(applicants) and call.opens<call.closes and call.budget>0,'invalid program')
    require(all(type(a.score) is int and 0<=a.score<=100 and type(a.requested) is int and a.requested>0
                and type(a.ready) is int and a.ready>=call.closes for a in applicants),'invalid evidence fixture')
    def scope(e): deny(e.world=='w','FIXTURE_WORLD_ONLY')
    def act(db,tick):
        deny(db.execute("SELECT 1 FROM enacted_act WHERE world_id='w' AND act_id=? AND version='1' AND status='EFFECTIVE' AND effective_at<=?",(call.act,tick)).fetchone(),'NO_EFFECTIVE_ACT')
    def remaining(db,tick):
        act(db,tick)
        row=db.execute("""SELECT "limit" FROM appropriation WHERE world_id='w' AND appropriation_id=?
            AND currency='TEST' AND enacted_act_088_act_id=? AND enacted_act_088_version='1'
            AND valid_interval_from<=? AND (valid_interval_to IS NULL OR valid_interval_to>?)""",
            (call.appropriation,call.act,tick,tick)).fetchone()
        deny(row,'NO_ACTIVE_APPROPRIATION')
        used=sum(cents(v) for v, in db.execute("""SELECT amount FROM commitment WHERE world_id='w'
          AND appropriation_089_appropriation_id=? AND status IN ('RESERVED','PARTLY_PAID','SETTLED')""",(call.appropriation,)))
        return cents(row[0])-used
    def status(db):
        row=db.execute("SELECT status FROM r03_call WHERE world_id='w' AND call_id=?",(call.id,)).fetchone()
        return row[0] if row else None
    def eligible(db,a):
        return a.sector==call.sector and db.execute("""SELECT 1 FROM enterprise e JOIN account_owner o
          ON o.world_id=e.world_id AND o.alt_enterprise_enterprise_id=e.enterprise_id AND o.owner_kind='ENTERPRISE'
          JOIN account ac ON ac.world_id=o.world_id AND ac.account_owner_owner_id=o.owner_id
          WHERE e.world_id='w' AND e.enterprise_id=? AND e.territory_territory_id=? AND e.country_instance_id='c'
          AND e.status='TEST_ACTIVE' AND ac.account_id=? AND ac.status='OPEN' AND ac.currency='TEST'""",
          (a.enterprise,call.territory,a.account)).fetchone()
    def valid_call(p): return p=={'call':call.id}
    def valid_application(p): return set(p)=={'call','enterprise'} and p['call']==call.id and type(p['enterprise']) is str and p['enterprise'] in registry
    def open_call(db,e,k):
        scope(e); deny(status(db) is None and e.tick==call.opens,'NOT_OPENING_DATE')
        deny(remaining(db,e.tick)>=call.budget,'INSUFFICIENT_PROGRAM_BUDGET')
        db.execute("INSERT INTO r03_call VALUES('w',?,?,?,?,?,?,?,'1',?,'OPEN')",
          (call.id,call.sector,call.territory,call.opens,call.closes,call.budget,call.act,call.appropriation))
    def submit(db,e,k):
        scope(e); a=registry[e.payload['enterprise']]
        deny(status(db)=='OPEN' and call.opens<=e.tick<call.closes,'APPLICATION_CLOSED')
        deny(eligible(db,a),'INELIGIBLE_APPLICANT')
        deny(not db.execute("SELECT 1 FROM r03_application WHERE world_id='w' AND call_id=? AND enterprise_id=?",(call.id,a.enterprise)).fetchone(),'DUPLICATE_APPLICATION')
        db.execute("INSERT INTO r03_application VALUES('w',?,?,?,?,?,'SUBMITTED')",(call.id,a.enterprise,e.tick,a.score,a.requested))
    def select(db,e,k):
        scope(e); deny(status(db)=='OPEN' and e.tick>=call.closes,'NOT_READY_TO_SELECT')
        available=min(call.budget,remaining(db,e.tick))
        # Pinned evidence scores, descending; stable enterprise ID tie-break, no partial award.
        rows=db.execute("SELECT enterprise_id,requested FROM r03_application WHERE world_id='w' AND call_id=? ORDER BY score DESC,enterprise_id",(call.id,)).fetchall()
        for enterprise,cost in rows:
            a=registry[enterprise]
            awarded=bool(eligible(db,a)) and cost<=available
            if awarded:
                cid='grant-'+call.id+'-'+enterprise
                db.execute("INSERT INTO commitment VALUES('w',?,?,'RESERVED',?,NULL)",(cid,amount(cost),call.appropriation))
                db.execute("INSERT INTO r03_award VALUES('w',?,?,?,?,'AWARDED',NULL,NULL)",(call.id,enterprise,cost,cid))
                available-=cost
            db.execute("UPDATE r03_application SET status=? WHERE world_id='w' AND call_id=? AND enterprise_id=?",('AWARDED' if awarded else 'UNFUNDED',call.id,enterprise))
        db.execute("UPDATE r03_call SET status='SELECTED' WHERE world_id='w' AND call_id=?",(call.id,))
    def award(db,a):
        return db.execute("SELECT amount,commitment_id,status,verified_at FROM r03_award WHERE world_id='w' AND call_id=? AND enterprise_id=?",(call.id,a.enterprise)).fetchone()
    def verify(db,e,k):
        scope(e); a=registry[e.payload['enterprise']]; row=award(db,a)
        deny(row and row[2]=='AWARDED' and e.tick>=a.ready and eligible(db,a),'GRANT_CONDITION_UNMET')
        db.execute("UPDATE r03_award SET status='VERIFIED',verified_at=? WHERE world_id='w' AND call_id=? AND enterprise_id=?",(e.tick,call.id,a.enterprise))
    def pay(db,e,k):
        scope(e); a=registry[e.payload['enterprise']]; row=award(db,a)
        deny(row and row[2]=='VERIFIED' and row[3]<=e.tick and eligible(db,a),'GRANT_NOT_PAYABLE')
        cost,cid,_,_=row
        deny(db.execute("SELECT amount,status FROM commitment WHERE world_id='w' AND commitment_id=? AND appropriation_089_appropriation_id=?",(cid,call.appropriation)).fetchone()==(amount(cost),'RESERVED'),'INVALID_COMMITMENT')
        deny(balance(db,'treasury')>=cost,'TREASURY_LIQUIDITY')
        entry(db,e.command,[('treasury','CREDIT',cost),(a.account,'DEBIT',cost)],tick=e.tick)
        db.execute("UPDATE commitment SET status='SETTLED' WHERE world_id='w' AND commitment_id=?",(cid,))
        db.execute("UPDATE r03_award SET status='PAID',journal_id=? WHERE world_id='w' AND call_id=? AND enterprise_id=?",(e.command,call.id,a.enterprise))
    for realm,kind,validator,handler in [('PA','OpenFundingCall',valid_call,open_call),('EE','SubmitApplication',valid_application,submit),
       ('PF','SelectAwards',valid_call,select),('PA','VerifyGrant',valid_application,verify),('PF','PayGrant',valid_application,pay)]:
        kernel.registry.register(realm,kind,'1',validator,handler)

def relief_rates(db,tick,policy,classification):
    """Only explicit enterprise-sector mapping and matching territory/active act.
    Overlapping applicable relief rules fail closed, not stack.
    """
    rates={}
    for account,(enterprise,sector) in sorted(classification.items()):
        rows=db.execute("""SELECT t.rate FROM r03_tax_relief t JOIN enacted_act a ON a.world_id=t.world_id
          AND a.act_id=t.act_id AND a.version=t.act_version JOIN enterprise e ON e.world_id=t.world_id
          AND e.territory_territory_id=t.territory AND e.enterprise_id=? AND e.country_instance_id='c' AND e.status='TEST_ACTIVE'
          WHERE t.world_id='w' AND t.sector=? AND t.starts<=? AND t.ends>?
          AND a.status='EFFECTIVE' AND a.effective_at<=?""",(enterprise,sector,tick,tick,tick)).fetchall()
        require(len(rows)<=1,'ambiguous fiscal relief')
        if rows:
            require(rows[0][0]<=policy.tax_bps,'not a reduced tax rate')
            rates[account]=rows[0][0]
    return rates
