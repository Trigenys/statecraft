"""Bounded legal hierarchy over existing versioned CL rules. Catala-inspired
explicit exceptions; no Catala code copied, no default country law asserted."""
import json
from runtime_reference import require,Rejected,canonical
def resolve(db,world,country,topic,tick):
    require(db.in_transaction,'owner transaction required')
    rows=db.execute("""SELECT rule_id,version,source_ref FROM rule_version
      WHERE world_id=? AND world_country_034_country_instance_id=? AND valid_interval_from<=?
      AND (valid_interval_to IS NULL OR valid_interval_to>?) AND recorded_at<=?""",(world,country,tick,tick,tick)).fetchall()
    rules={}
    for id,version,raw in rows:
        try:d=json.loads(raw)
        except (ValueError,TypeError):continue
        if not isinstance(d,dict) or d.get('kind')!='JA_NORM' or d.get('topic')!=topic:continue
        if id in rules or set(d)!={'kind','topic','rank','overrides','value'} or type(d['rank']) is not int or not 1<=d['rank']<=100 or type(d['value']) is not int or not 1<=d['value']<=(10**12 if topic=='civil_restitution_cap' else 365) or type(d['overrides']) is not list or any(type(x) is not str or not x for x in d['overrides']) or len(set(d['overrides']))!=len(d['overrides']):
            raise Rejected('INVALID_NORM')
        rules[id]=(version,d)
    if not rules:raise Rejected('NO_APPLICABLE_NORM')
    def walk(id,path):
        if id in path:raise Rejected('CYCLIC_EXCEPTION')
        d=rules[id][1]
        for x in d['overrides']:
            if x not in rules or rules[x][1]['rank']>d['rank']:raise Rejected('INVALID_EXCEPTION')
            walk(x,path|{id})
    for id in rules:walk(id,set())
    rank=max(d['rank'] for _,d in rules.values())
    top={id for id,(_,d) in rules.items() if d['rank']==rank}
    removed={x for id in top for x in rules[id][1]['overrides']}
    winners=top-removed
    if len(winners)!=1:raise Rejected('CONFLICTING_NORMS')
    id=next(iter(winners));version,d=rules[id]
    return id,version,d['value']

def eligible(db,world,country,actor,tick):
    """Only this narrow office restriction, not full electoral eligibility."""
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='ja_disqualification'").fetchone():return True
    return not bool(db.execute("""SELECT 1 FROM ja_disqualification d JOIN judgment j ON j.world_id=d.world AND j.case_file_083_review_id=d.id AND j.version='2'
      WHERE d.world=? AND d.country=? AND d.actor=? AND d.start<=? AND d.end>? AND j.status='DISQUALIFY' AND j.effective_at<=d.start""",(world,country,actor,tick,tick)).fetchone())
