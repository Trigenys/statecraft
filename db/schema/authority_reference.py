"""Scoped institutional authority reference, using existing CL/GT candidate relations.
Trusted owner transaction only. Competence entries are fictional, explicit and fail closed.
No production guards or national legal rules are changed.
"""
from dataclasses import dataclass
import json
from runtime_reference import Rejected, canonical, require


@dataclass(frozen=True)
class Competence:
    pack: str
    pack_version: str
    manifest_hash: str
    rule: str
    rule_version: str
    rule_source: str
    office: str
    office_version: str
    action: str
    ceiling: int | None = None  # minor units, only if this action is monetary
    currency: str | None = None


@dataclass(frozen=True)
class Request:
    actor: str
    mandate: str
    country: str
    jurisdiction: str
    territory: str
    action: str
    rule: str
    version: str
    amount: int | None = None
    currency: str | None = None


def deny_unless(ok,reason):
    if not ok: raise Rejected(reason)


class Authority:
    def __init__(self,competences):
        self.specs={}
        for c in competences:
            key=(c.pack,c.pack_version,c.rule,c.rule_version,c.office,c.office_version,c.action)
            require(key not in self.specs,'duplicate competence')
            require((c.ceiling is None and c.currency is None) or
                    (type(c.ceiling) is int and c.ceiling>=0 and type(c.currency) is str and c.currency),'invalid ceiling')
            self.specs[key]=c

    def effective_status(self,db,world,mandate,tick):
        rows=db.execute("""SELECT h.effective_at,h.recorded_at,h.resulting_status,h.reason_fact_fact_id,
           f.source_realm,f.source_ref,f.recorded_at FROM mandate_status_history h JOIN domain_fact f
           ON f.world_id=h.world_id AND f.fact_id=h.reason_fact_fact_id
           WHERE h.world_id=? AND h.mandate_id=? AND h.effective_at<=? AND h.recorded_at<=?
           ORDER BY h.effective_at DESC,h.recorded_at DESC,h.change_id""",(world,mandate,tick,tick)).fetchall()
        deny_unless(rows,'NO_MANDATE_HISTORY')
        top=rows[0]
        deny_unless(len(rows)==1 or rows[1][:2]!=top[:2],'AMBIGUOUS_MANDATE_HISTORY')
        effective,recorded,status,fact,realm,source,fact_recorded=top
        fixture=source==canonical(dict(event='TEST_MANDATE_STATUS',mandate=mandate,status=status,effective=effective,recorded=recorded))
        judicial=False
        if not fixture and status=='SUSPENDED' and db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='ja_suspension'").fetchone():
            row=db.execute("""SELECT s.id FROM ja_suspension s JOIN judgment j ON j.world_id=s.world AND j.case_file_083_review_id=s.id AND j.version='2'
              WHERE s.world=? AND s.mandate=? AND s.fact=? AND j.status='SUSPEND_MANDATE' AND j.effective_at<=?""",(world,mandate,fact,effective)).fetchone()
            judicial=bool(row and source==canonical(dict(event='JA_MANDATE_SUSPENSION',case=row[0],mandate=mandate,status=status,effective=effective,recorded=recorded)))
        continuity=False
        if not fixture and not judicial and db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='cl_vacancy'").fetchone():
            if status=='ENDED':
                row=db.execute("SELECT case_id FROM cl_vacancy WHERE world=? AND mandate=? AND fact=?",(world,mandate,fact)).fetchone()
                event='JA_OFFICE_VACANCY'
            elif status=='ACTIVE':
                row=db.execute("SELECT previous FROM cl_interim WHERE world=? AND mandate=? AND fact=?",(world,mandate,fact)).fetchone()
                event='CL_INTERIM_APPOINTMENT'
            else:row=None;event=''
            continuity=bool(row and source==canonical(dict(event=event,mandate=mandate,related=row[0],status=status,effective=effective,recorded=recorded)))
        deny_unless(realm=='CL' and fact_recorded<=recorded and (fixture or judicial or continuity),'UNVERIFIED_MANDATE_HISTORY')
        return status

    def check(self,db,world,request):
        require(db.in_transaction,'authority must be checked inside owner transaction')
        deny_unless(isinstance(request,Request),'BAD_AUTHORITY_REQUEST')
        q=request
        tickrow=db.execute("SELECT logical_time FROM world_session WHERE world_id=?",(world,)).fetchone()
        deny_unless(tickrow,'UNKNOWN_WORLD')
        tick=tickrow[0]
        from legal_reference import eligible
        deny_unless(eligible(db,world,q.country,q.actor,tick),'OFFICE_DISQUALIFICATION')
        deny_unless(db.execute("SELECT 1 FROM character WHERE world_id=? AND character_id=? AND life_status='ALIVE'",(world,q.actor)).fetchone(),'ACTOR_UNAVAILABLE')
        row=db.execute("""SELECT m.status,m.office_definition_039_office_id,m.office_definition_039_version,
              wc.country_pack_manifest_002_pack_id,wc.country_pack_manifest_002_version,p.manifest_hash
              FROM mandate m JOIN office_definition o ON o.world_id=m.world_id AND o.office_id=m.office_definition_039_office_id
              AND o.version=m.office_definition_039_version
              JOIN jurisdiction j ON j.world_id=m.world_id AND j.jurisdiction_id=m.jurisdiction_040_jurisdiction_id
              JOIN world_country wc ON wc.world_id=j.world_id AND wc.country_instance_id=j.world_country_036_country_instance_id
              JOIN country_pack_manifest p ON p.pack_id=wc.country_pack_manifest_002_pack_id AND p.version=wc.country_pack_manifest_002_version
              WHERE m.world_id=? AND m.mandate_id=? AND m.character_038_character_id=? AND j.jurisdiction_id=?
              AND wc.country_instance_id=? AND o.world_country_035_country_instance_id=wc.country_instance_id
              AND wc.status='ACTIVE' AND p.status='QUALIFIED'
              AND m.valid_interval_from<=? AND (m.valid_interval_to IS NULL OR m.valid_interval_to>?)
              AND o.valid_interval_from<=? AND (o.valid_interval_to IS NULL OR o.valid_interval_to>?)
              AND j.valid_interval_from<=? AND (j.valid_interval_to IS NULL OR j.valid_interval_to>?)""",
              (world,q.mandate,q.actor,q.jurisdiction,q.country,tick,tick,tick,tick,tick,tick)).fetchone()
        deny_unless(row,'OUTSIDE_MANDATE_SCOPE')
        status,office,edition,pack,pversion,manifest=row
        history=self.effective_status(db,world,q.mandate,tick)
        deny_unless(status==history,'STALE_MANDATE_STATUS')
        deny_unless(history=='ACTIVE','MANDATE_NOT_ACTIVE')
        deny_unless(db.execute("""SELECT 1 FROM link_ma_037_territory_jurisdiction
              WHERE world_id=? AND right_jurisdiction_id=? AND left_pack_id=? AND left_version=? AND left_territory_id=?""",
              (world,q.jurisdiction,pack,pversion,q.territory)).fetchone(),'OUTSIDE_TERRITORY')
        c=self.specs.get((pack,pversion,q.rule,q.version,office,edition,q.action))
        deny_unless(c and c.manifest_hash==manifest,'NO_QUALIFIED_COMPETENCE')
        rules=db.execute("""SELECT version,source_ref FROM rule_version WHERE world_id=? AND rule_id=?
             AND world_country_034_country_instance_id=? AND valid_interval_from<=?
             AND (valid_interval_to IS NULL OR valid_interval_to>?) AND recorded_at<=?""",
             (world,q.rule,q.country,tick,tick,tick)).fetchall()
        deny_unless(rules==[(q.version,c.rule_source)],'RULE_NOT_EFFECTIVE_OR_AMBIGUOUS')
        if c.ceiling is None:
            deny_unless(q.amount is None and q.currency is None,'UNEXPECTED_FINANCIAL_REQUEST')
        else:
            deny_unless(type(q.amount) is int and 0<q.amount<=c.ceiling and q.currency==c.currency,'COMPETENCE_LIMIT')
        return {'actor':q.actor,'mandate':q.mandate,'office':office,'office_version':edition,
                'country':q.country,'territory':q.territory,'rule':q.rule,'version':q.version,'action':q.action,'tick':tick}
