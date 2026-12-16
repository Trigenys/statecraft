"""Bounded public investment owner adapter for the existing reference kernel.
Fictional approved act and construction verification, no real procurement or national rules.
"""
from dataclasses import dataclass, replace
from qualify_economic_reference import entry,balance,amount
from qualify_transactions import cents
from runtime_reference import Rejected,require
from multisector_reference import RECIPES

@dataclass(frozen=True)
class Project:
    id:str
    cost:int
    capacity:int  # water units per tick; one unit supports one additional food unit in fixture
    contractor:str
    earliest_verification:int

def deny(ok,reason):
    if not ok: raise Rejected(reason)

def install(kernel,projects):
    specs={p.id:p for p in projects}
    require(len(specs)==len(projects),'duplicate project')
    for p in projects:
        require(type(p.cost) is int and p.cost>0 and type(p.capacity) is int and p.capacity>0
                and type(p.earliest_verification) is int and p.earliest_verification>=0
                and p.contractor in ('firm','transport','agriculture'),'invalid project specification')
    def valid(payload):
        return set(payload)=={'project'} and type(payload['project']) is str and payload['project'] in specs
    def spec(e):
        deny(e.world=='w','FIXTURE_WORLD_ONLY')
        return specs[e.payload['project']]
    def state(db,p):
        row=db.execute("SELECT status FROM infrastructure_project WHERE world_id='w' AND project_id=?",(p.id,)).fetchone()
        return row[0] if row else None
    def act(db,tick):
        deny(db.execute("SELECT 1 FROM enacted_act WHERE world_id='w' AND act_id='investment-act' AND version='1' AND status='EFFECTIVE' AND effective_at<=?",(tick,)).fetchone(),'NO_EFFECTIVE_ACT')
    def budget(db,tick):
        act(db,tick)
        row=db.execute("""SELECT "limit" FROM appropriation WHERE world_id='w' AND appropriation_id='investment'
          AND currency='TEST' AND enacted_act_088_act_id='investment-act' AND enacted_act_088_version='1'
          AND valid_interval_from<=? AND (valid_interval_to IS NULL OR valid_interval_to>?)""",(tick,tick)).fetchone()
        deny(row,'NO_ACTIVE_APPROPRIATION')
        used=sum(cents(v) for v, in db.execute("""SELECT amount FROM commitment WHERE world_id='w'
          AND appropriation_089_appropriation_id='investment' AND status IN ('RESERVED','PARTLY_PAID','SETTLED')"""))
        return cents(row[0])-used
    def propose(db,e,k):
        p=spec(e); deny(state(db,p) is None,'PROJECT_EXISTS')
        db.execute("INSERT INTO infrastructure_project VALUES('w',?,'PROPOSED',NULL,NULL)",(p.id,))
    def authorize(db,e,k):
        p=spec(e); deny(state(db,p)=='PROPOSED','PROJECT_NOT_PROPOSED')
        deny(budget(db,e.tick)>=p.cost,'BUDGET_INSUFFICIENT')
        # Authority of a particular actor is not proved here; the fixture pins an enacted act.
        db.execute("UPDATE infrastructure_project SET status='EXECUTING',act_act_id='investment-act',act_version='1' WHERE world_id='w' AND project_id=?",(p.id,))
        db.execute("INSERT INTO commitment VALUES('w',?,?,'RESERVED','investment',NULL)",('commit-'+p.id,amount(p.cost)))
        db.execute("INSERT INTO procurement_contract VALUES('w',?,'TEST_AWARDED',?,NULL,NULL)",('contract-'+p.id,p.id))
        db.execute("INSERT INTO delivery_milestone VALUES('w',?,'PENDING',NULL,?)",('milestone-'+p.id,p.id))
        db.execute("INSERT INTO public_asset VALUES('w',?,'SERVICE_EQUIPMENT','TEST_READY','p','1','t','c')",('asset-'+p.id,))
        db.execute("INSERT INTO link_ma_121_infrastructure_project_public_asset VALUES('w',?,?)",(p.id,'asset-'+p.id))
    def verify(db,e,k):
        p=spec(e); deny(state(db,p)=='EXECUTING','PROJECT_NOT_EXECUTING')
        deny(e.tick>=p.earliest_verification,'CONSTRUCTION_NOT_READY')
        row=db.execute("SELECT status FROM delivery_milestone WHERE world_id='w' AND milestone_id=? AND infrastructure_project_120_project_id=?",('milestone-'+p.id,p.id)).fetchone()
        deny(row==('PENDING',),'MILESTONE_NOT_PENDING')
        db.execute("UPDATE delivery_milestone SET status='VERIFIED',verified_at=? WHERE world_id='w' AND milestone_id=?",(e.tick,'milestone-'+p.id))
        db.execute("INSERT INTO financial_obligation VALUES('w',?,?,'TEST',?,'OPEN',?)",('ob-'+p.id,amount(p.cost),e.tick,'commit-'+p.id))
        db.execute("INSERT INTO obligation_source VALUES('w',?,'primary','PROCUREMENT_CONTRACT','PRIMARY',NULL,NULL,?,NULL,NULL,NULL,NULL)",('ob-'+p.id,'contract-'+p.id))
    def pay(db,e,k):
        p=spec(e); deny(state(db,p)=='EXECUTING','PROJECT_NOT_EXECUTING')
        row=db.execute("""SELECT o.amount,o.status,c.status,m.status,m.verified_at
           FROM financial_obligation o JOIN commitment c ON c.world_id=o.world_id AND c.commitment_id=o.commitment_090_commitment_id
           JOIN delivery_milestone m ON m.world_id=o.world_id AND m.infrastructure_project_120_project_id=?
           JOIN obligation_source s ON s.world_id=o.world_id AND s.obligation_id=o.obligation_id
           WHERE o.world_id='w' AND o.obligation_id=? AND c.commitment_id=? AND m.milestone_id=?
           AND s.source_kind='PROCUREMENT_CONTRACT' AND s.source_role='PRIMARY' AND s.alt_procurement_contract_procurement_id=?""",
           (p.id,'ob-'+p.id,'commit-'+p.id,'milestone-'+p.id,'contract-'+p.id)).fetchone()
        deny(row and row[:4]==(amount(p.cost),'OPEN','RESERVED','VERIFIED') and row[4]<=e.tick,'NO_PAYABLE_VERIFIED_OBLIGATION')
        deny(balance(db,'treasury')>=p.cost,'TREASURY_LIQUIDITY')
        entry(db,e.command,[('treasury','CREDIT',p.cost),(p.contractor,'DEBIT',p.cost)],tick=e.tick)
        db.execute("INSERT INTO payment_allocation VALUES('w',?,?,'TEST',?,?)",('alloc-'+p.id,amount(p.cost),'ob-'+p.id,e.command))
        db.execute("UPDATE financial_obligation SET status='SETTLED' WHERE world_id='w' AND obligation_id=?",('ob-'+p.id,))
        db.execute("UPDATE commitment SET status='SETTLED' WHERE world_id='w' AND commitment_id=?",('commit-'+p.id,))
    def commission(db,e,k):
        p=spec(e); deny(state(db,p)=='EXECUTING','PROJECT_NOT_EXECUTING')
        # Fixture chooses payment-before-commission; not a universal rule.
        row=db.execute("""SELECT m.verified_at FROM delivery_milestone m JOIN link_ma_121_infrastructure_project_public_asset l
          ON l.world_id=m.world_id AND l.left_project_id=m.infrastructure_project_120_project_id
          JOIN financial_obligation o ON o.world_id=m.world_id AND o.obligation_id=?
          WHERE m.world_id='w' AND m.milestone_id=? AND m.status='VERIFIED'
          AND l.right_asset_id=? AND o.status='SETTLED'""",('ob-'+p.id,'milestone-'+p.id,'asset-'+p.id)).fetchone()
        deny(row and row[0]<=e.tick,'PROJECT_NOT_READY')
        db.execute("INSERT INTO asset_capacity_contribution VALUES('w',?,?,'litre_per_tick',?,NULL,'irrigation',?)",
                   ('capacity-'+p.id,str(p.capacity),e.tick+1,'asset-'+p.id))
        db.execute("UPDATE infrastructure_project SET status='RECEIVED' WHERE world_id='w' AND project_id=?",(p.id,))
    for realm,kind,fn in [('IP','ProposeProject',propose),('PF','AuthorizeProject',authorize),
                          ('IP','VerifyProject',verify),('PF','PayProject',pay),('IP','CommissionProject',commission)]:
        kernel.registry.register(realm,kind,'1',valid,fn)

def recipes_at(db,tick):
    # A fictional irrigation productivity constraint, explicitly one extra unit per water unit.
    rows=db.execute("""SELECT c.capacity,c.unit FROM asset_capacity_contribution c
      JOIN link_ma_121_infrastructure_project_public_asset l ON l.world_id=c.world_id AND l.right_asset_id=c.public_asset_183_asset_id
      JOIN infrastructure_project p ON p.world_id=l.world_id AND p.project_id=l.left_project_id
      WHERE c.world_id='w' AND c.public_service_182_service_id='irrigation' AND p.status='RECEIVED'
      AND c.valid_interval_from<=? AND (c.valid_interval_to IS NULL OR c.valid_interval_to>?)""",(tick,tick)).fetchall()
    require(all(u=='litre_per_tick' and q.isdigit() and int(q)>0 for q,u in rows),'bad capacity unit')
    extra=sum(int(q) for q,u in rows)
    return tuple(replace(r,capacity=r.capacity+extra) if r.sector=='agriculture' else r for r in RECIPES)
