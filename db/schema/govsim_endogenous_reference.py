"""Adapt GovSim's endogenous threshold and deadline rules to verified MM facts.
Research fixture; diagnostics only, no fiscal or legal authority.
"""
import json
from dataclasses import dataclass
from runtime_reference import require,Rejected,fingerprint
from causal_reference import Plan,PolicyRegistry
from situation_reference import Chart

TRIGGER=('MM','EnergyOutputObserved','1')
OPEN=('MO','CrisisOpened','1')
ASSESS=('MO','CrisisAssessed','1')

@dataclass(frozen=True)
class Rule:
    id:str
    threshold:int
    duration:int

def observations(db,w,tick):
    rows=db.execute("""SELECT f.fact_id,f.source_ref,f.occurred_at,p.evidence,p.command_id
      FROM domain_fact f JOIN r03_unified_period p ON p.world_id=f.world_id AND p.tick=f.occurred_at
      WHERE f.world_id=? AND f.source_realm='MM' AND f.occurred_at<=? AND json_valid(f.source_ref)
      AND json_extract(f.source_ref,'$.event')='EnergyOutputObserved'
      AND json_extract(f.source_ref,'$.version')='1' ORDER BY f.commit_sequence""",(w,tick)).fetchall()
    result=[]
    for fid,raw,at,evidence,command in rows:
        body=json.loads(raw)
        severity=max(0,100-json.loads(evidence)['upstream_output']['firm'])
        require(body['command']==command and body['source']=={'period':at,'severity':severity},'energy fact mismatch')
        result.append((fid,at,severity))
    return result

def chart():
    return Chart({'crisis':{'initial':'quiet','states':['quiet','active.monitoring','closed.recovered','active.escalated','active.unconfirmed'],
      'rules':[{'from':'quiet','to':'active.monitoring','trigger':list(OPEN)},
               {'from':'active.monitoring','to':'closed.recovered','trigger':list(ASSESS),'max':39},
               {'from':'active.monitoring','to':'active.unconfirmed','trigger':list(ASSESS),'min':40,'max':79},
               {'from':'active.monitoring','to':'active.escalated','trigger':list(ASSESS),'min':80}]}})

def install(kernel,events,rules):
    require(rules and len({r.id for r in rules})==len(rules),'duplicate or empty crisis rules')
    require(all(type(r.id) is str and r.id and type(r.threshold) is int and 80<=r.threshold<=100
        and type(r.duration) is int and 1<=r.duration<=365 for r in rules),'bad crisis rule')
    byid={r.id:r for r in rules}
    def valid(p):
        return set(p)=={'rule','incident','deadline'} and p['rule'] in byid and type(p['incident']) is str and type(p['deadline']) is int
    def opened(db,e,s):
        rows=observations(db,e.world,e.tick)
        origin=next((x for x in rows if x[0]==e.cause),None)
        return bool(origin and s==dict(e.payload,severity=origin[2])) and db.execute("SELECT 1 FROM publication WHERE world_id=? AND publication_id=? AND published_at=?",(e.world,e.payload['incident'],e.tick)).fetchone()==(1,)
    def assessed(db,e,s):
        return s==assessment(db,e)
    def assessment(db,e):
        rows=observations(db,e.world,e.tick)
        # No extrapolation: a reading from an earlier tick is not proof of current recovery/escalation.
        fresh=bool(rows and rows[-1][1]==e.tick)
        severity=rows[-1][2] if fresh else None
        c=chart()
        state=c.step(c.step(c.initial(),OPEN,100),ASSESS,severity if fresh else 50)['crisis']
        return dict(e.payload,severity=severity,fresh=fresh,state=state)
    events.register(*OPEN,'OpenEnergyCrisis',opened,command_version='1')
    events.register(*ASSESS,'AssessEnergyCrisis',assessed,command_version='1')
    def open_incident(db,e,k):
        rule=byid[e.payload['rule']]
        rows=observations(db,e.world,e.tick)
        source=next((x for x in rows if x[0]==e.cause),None)
        if not source or source[2]<rule.threshold or e.tick!=source[1] or e.payload['deadline']!=e.tick+rule.duration:
            raise Rejected('INVALID_CRISIS_EVIDENCE')
        expected='crisis-'+fingerprint([e.world,rule.id,e.cause])
        if e.payload['incident']!=expected:raise Rejected('INVALID_INCIDENT')
        db.execute("INSERT INTO publication VALUES(?,?,?,'RESTRICTED')",(e.world,expected,e.tick))
        f=events.emit(db,k,e,'opened-'+expected,OPEN[1],'1',dict(e.payload,severity=source[2]))
        p=PolicyRegistry(events)
        p.register('crisis-deadline','1',OPEN,lambda _: [Plan('assessment','MO','AssessEnergyCrisis','1',e.payload,rule.duration,'PUBLICATION_OBSERVATION')])
        p.route(db,k,f)
    def assess_incident(db,e,k):
        row=db.execute('SELECT source_ref,occurred_at FROM domain_fact WHERE world_id=? AND fact_id=? AND source_realm=\'MO\'',(e.world,e.cause)).fetchone()
        if not row or e.tick!=e.payload['deadline']:raise Rejected('INVALID_CRISIS_DEADLINE')
        body=json.loads(row[0])
        origin=body.get('source',{})
        if body.get('event')!=OPEN[1] or body.get('version')!='1' or any(origin.get(key)!=value for key,value in e.payload.items()) or type(origin.get('severity')) is not int or origin['severity']<byid[e.payload['rule']].threshold:
            raise Rejected('INVALID_CRISIS_ORIGIN')
        result=assessment(db,e)
        events.emit(db,k,e,'assessed-'+e.payload['incident'],ASSESS[1],'1',result)
        require(result['state']!='active.monitoring','unclassified assessment')
    kernel.registry.register('MO','OpenEnergyCrisis','1',valid,open_incident)
    kernel.registry.register('MO','AssessEnergyCrisis','1',valid,assess_incident)
    def observe(db,k,f):
        rows=observations(db,f.world,f.tick)
        require(rows and rows[-1]==(f.fact,f.tick,f.source['severity']),'unverified crisis observation')
        previous=rows[-2][2] if len(rows)>1 else -1
        p=PolicyRegistry(events)
        def plans(_):
            return [Plan(r.id,'MO','OpenEnergyCrisis','1',
               {'rule':r.id,'incident':'crisis-'+fingerprint([f.world,r.id,f.fact]),'deadline':f.tick+r.duration},
               0,'PUBLICATION_OBSERVATION') for r in sorted(rules,key=lambda x:x.id)
               if previous<r.threshold<=f.source['severity']]
        p.register('energy-crises','1',TRIGGER,plans)
        return p.route(db,k,f)
    return observe
