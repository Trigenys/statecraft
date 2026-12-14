"""Candidate causal reference on the existing SQLite owner kernel.
Policies return command proposals only. Trusted pure policy callbacks, not a sandbox.
No production guards are removed here.
"""
import json
from dataclasses import dataclass
from runtime_reference import Envelope, require, canonical, fingerprint, instant, PHASES, REALMS


@dataclass(frozen=True)
class Event:
    world: str
    fact: str
    realm: str
    kind: str
    version: str
    tick: int
    phase: str
    source: dict


@dataclass(frozen=True)
class Plan:
    slot: str
    realm: str
    kind: str
    version: str
    payload: dict
    delay: int
    phase: str
    priority: int = 0


class EventRegistry:
    def __init__(self):
        self.specs={}
        self.producer_versions={}
    def register(self,realm,kind,version,command_kind,validate,command_version=None):
        key=(realm,kind,version)
        require(realm in REALMS and all(type(x) is str and x for x in (kind,version,command_kind)),'invalid event identity')
        require(key not in self.specs and callable(validate),'duplicate or invalid event registration')
        require(command_version is None or (type(command_version) is str and bool(command_version)),'invalid producer version')
        self.specs[key]=(command_kind,validate)
        self.producer_versions[key]=command_version
    def emit(self,db,kernel,e,fact,kind,version,source):
        require(db.in_transaction,'event outside owner transaction')
        require(type(fact) is str and fact and type(source) is dict,'invalid event data')
        spec=self.specs.get((e.realm,kind,version))
        require(spec and spec[0]==e.kind,'unregistered event or producer')
        expected=self.producer_versions[(e.realm,kind,version)]
        require(expected is None or e.version==expected,'event producer version mismatch')
        require(kernel.clock(db,e.world)==instant(e.tick,e.phase),'event at wrong instant')
        require(kernel.read(db,e.world,e.schedule)==(e,'PENDING'),'event outside current command')
        require(db.execute("""SELECT payload_fingerprint,status,committed_at FROM command_receipt
           WHERE world_id=? AND command_id=?""",(e.world,e.command)).fetchone()==(fingerprint(e.body()),'APPLIED',e.tick),'event lacks matching receipt')
        require(spec[1](db,e,source) is True,'event source not verified')
        require(not db.execute("""SELECT 1 FROM domain_fact WHERE world_id=? AND json_valid(source_ref)
           AND json_extract(source_ref,'$.command')=? AND json_extract(source_ref,'$.event')=? AND json_extract(source_ref,'$.version')=?""",
           (e.world,e.command,kind,version)).fetchone(),'event already emitted by command')
        seq=db.execute('SELECT coalesce(max(commit_sequence),0)+1 FROM domain_fact WHERE world_id=?',(e.world,)).fetchone()[0]
        body=dict(event=kind,version=version,command=e.command,phase=e.phase,source=source)
        db.execute("INSERT INTO domain_fact VALUES(?,?,?,?,?,?,NULL,NULL,?)",(e.world,fact,e.realm,canonical(body),e.tick,e.tick,seq))
        if e.cause:
            old=db.execute("SELECT commit_sequence FROM domain_fact WHERE world_id=? AND fact_id=?",(e.world,e.cause)).fetchone()
            require(old and old[0]<seq,'invalid causal order')
            db.execute("INSERT INTO causal_link VALUES(?,?,?,'COMMAND_CAUSE',NULL,NULL,NULL)",(e.world,e.cause,fact))
        return Event(e.world,fact,e.realm,kind,version,e.tick,e.phase,source)


class PolicyRegistry:
    def __init__(self,events,max_plans=32):
        require(type(max_plans) is int and max_plans>0,'invalid bound')
        self.events=events
        self.max_plans=max_plans
        self.rules={}
    def register(self,id,version,trigger,evaluate):
        require(all(type(x) is str and x for x in (id,version)) and trigger in self.events.specs,'invalid policy')
        require((id,version) not in self.rules and callable(evaluate),'duplicate or invalid policy')
        self.rules[(id,version)]=(trigger,evaluate)
    def route(self,db,kernel,event):
        require(db.in_transaction,'policy outside transaction')
        require(kernel.clock(db,event.world)==instant(event.tick,event.phase),'policy not at event instant')
        row=db.execute("SELECT source_realm,source_ref,occurred_at,recorded_at FROM domain_fact WHERE world_id=? AND fact_id=?",(event.world,event.fact)).fetchone()
        require(row and row[0]==event.realm and row[2:]==(event.tick,event.tick),'event not persisted')
        body=json.loads(row[1])
        require((body['event'],body['version'],body['phase'],body['source'])==(event.kind,event.version,event.phase,event.source),'persisted event mismatch')
        out=[]
        for (id,version),(trigger,evaluate) in sorted(self.rules.items()):
            if trigger!=(event.realm,event.kind,event.version): continue
            plans=list(evaluate(event))
            require(len(plans)+len(out)<=self.max_plans,'policy fanout bound exceeded')
            require(all(isinstance(p,Plan) and type(p.slot) is str and p.slot for p in plans),'invalid plan')
            require(len({p.slot for p in plans})==len(plans),'duplicate policy slot')
            for p in sorted(plans,key=lambda x:x.slot):
                require(type(p.delay) is int and p.delay>=0 and p.phase in PHASES,'invalid policy delay')
                tick=event.tick+p.delay
                if instant(tick,p.phase)<=instant(event.tick,event.phase): tick+=1
                identity=fingerprint(dict(world=event.world,fact=event.fact,policy=id,version=version,slot=p.slot))
                e=Envelope(event.world,'ps-'+identity,'pc-'+identity,p.realm,p.kind,p.version,tick,p.phase,p.priority,event.fact,p.payload)
                existing=db.execute("SELECT 1 FROM scheduled_event WHERE world_id=? AND schedule_id=?",(event.world,e.schedule)).fetchone()
                if existing:
                    require(kernel.read(db,event.world,e.schedule)[0]==e,'policy replay conflict')
                else:
                    kernel.enqueue(db,e)
                out.append(e)
        return out
