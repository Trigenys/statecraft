"""Research adapter: hierarchical scenario projection over verified owner events.
No new durable state, scheduler, or authority. Trusted versioned pack configuration.
"""
import json
import re
from copy import deepcopy
from transitions.extensions import HierarchicalMachine
from runtime_reference import require, canonical
from causal_reference import PolicyRegistry, Plan

def _tree(paths):
    nodes={}
    for path in paths:
        cursor=nodes
        for part in path.split('.'):
            require(re.fullmatch('[a-z][a-z0-9]*',part) is not None,'bad state path')
            cursor=cursor.setdefault(part,{})
    def emit(n):
        return [dict(name=k,children=emit(v)) if v else k for k,v in sorted(n.items())]
    return emit(nodes)

def _name(path): return path.replace('.','_')

class Chart:
    def __init__(self, regions):
        self.regions=deepcopy(regions)
        require(bool(regions),'empty chart')
        for region,spec in self.regions.items():
            states=spec['states']
            require(bool(states) and len(set(states))==len(states),'duplicate or empty states')
            _tree(states)
            require(not any(b.startswith(a+'.') for a in states for b in states if a!=b),'only leaf states allowed')
            require(spec['initial'] in states,'bad initial')
            for rule in spec['rules']:
                require(rule['from'] in states and rule['to'] in states,'bad endpoints')
                require(type(rule['trigger']) is list and len(rule['trigger'])==3,'bad trigger')
                require(type(rule.get('min',0)) is int and type(rule.get('max',100)) is int
                        and 0<=rule.get('min',0)<=rule.get('max',100)<=100,'bad severity interval')
                for other,value in rule.get('requires',{}).items():
                    require(other in regions and value in regions[other]['states'],'bad guard')
            for i,a in enumerate(spec['rules']):
                for b in spec['rules'][i+1:]:
                    if (a['from'],a['trigger'])!=(b['from'],b['trigger']): continue
                    compatible=all(k not in b.get('requires',{}) or b['requires'][k]==v
                                   for k,v in a.get('requires',{}).items())
                    overlap=max(a.get('min',0),b.get('min',0))<=min(a.get('max',100),b.get('max',100))
                    require(not (compatible and overlap),'ambiguous alternative')
    def initial(self):
        return {k:v['initial'] for k,v in sorted(self.regions.items())}
    def step(self, before, trigger, severity):
        require(type(severity) is int and 0<=severity<=100,'bad severity')
        require(set(before)==set(self.regions),'bad region set')
        after=dict(before)
        for k,spec in sorted(self.regions.items()):
            require(before[k] in spec['states'],'bad prior state')
            class Model: pass
            m=Model()
            machine=HierarchicalMachine(model=m,states=_tree(spec['states']),
                initial=_name(before[k]),auto_transitions=False,ignore_invalid_triggers=True)
            rules=[r for r in spec['rules'] if r['trigger']==list(trigger)]
            for r in rules:
                def guard(r=r):
                    return (r.get('min',0)<=severity<=r.get('max',100)
                            and all(before.get(key)==value for key,value in r.get('requires',{}).items()))
                machine.add_transition('signal',_name(r['from']),_name(r['to']),conditions=guard)
            if rules: m.signal()
            after[k]=m.state.replace('_','.')
        return after

def project(db, event, chart, triggers):
    """Replay only the matching world, situation and chart version through this fact.
    All rows are persisted owner facts; no arbitrary client snapshot is accepted.
    """
    require(db.in_transaction,'projection outside transaction')
    situation=event.source['situation']
    version=event.source['chart_version']
    require(type(situation) is str and bool(situation) and type(version) is str and bool(version),'bad situation identity')
    row=db.execute('SELECT commit_sequence FROM domain_fact WHERE world_id=? AND fact_id=?',
                   (event.world,event.fact)).fetchone()
    require(row is not None,'missing source fact')
    before=chart.initial()
    last=None
    for fact,realm,raw in db.execute('SELECT fact_id,source_realm,source_ref FROM domain_fact WHERE world_id=? AND commit_sequence<=? ORDER BY commit_sequence',(event.world,row[0])):
        try: body=json.loads(raw)
        except (ValueError,TypeError): continue
        if not isinstance(body,dict) or not isinstance(body.get('source'),dict): continue
        key=(realm,body.get('event'),body.get('version'))
        s=body['source']
        if key not in triggers or s.get('situation')!=situation: continue
        require(s.get('chart_version')==version,'mixed chart versions')
        after=chart.step(before,key,s['severity'])
        last=(fact,before,after,body)
        before=after
    require(last and last[0]==event.fact,'event not in chart')
    require(last[3]['source']==event.source and
            (last[3]['event'],last[3]['version'],last[3]['phase'])==(event.kind,event.version,event.phase),'event mismatch')
    return last[1],last[2]

def route(db,kernel,event,events,chart,chart_version,policy_id,reactions):
    require(event.source.get('chart_version')==chart_version,'wrong chart version')
    triggers=frozenset(tuple(r['trigger']) for s in chart.regions.values() for r in s['rules'])
    before,after=project(db,event,chart,triggers)
    # Existing registry validates the persisted event, schedules future owner commands,
    # bounds fanout and derives idempotent causal identities.
    policies=PolicyRegistry(events)
    plans=[]
    for region,old,new in reactions:
        if before[region]==old and after[region]==new and old!=new:
            plans.extend(reactions[(region,old,new)](event))
    policies.register(policy_id,chart_version,(event.realm,event.kind,event.version),lambda _:plans)
    return after,policies.route(db,kernel,event)
