"""Executable DC-09 reference kernel for candidate SQLite.
Research only: never lifts guards, never supplies institutional authorization.
The owner handler runs inside the transaction and must not commit or perform external I/O.
"""
from dataclasses import dataclass
from contextlib import contextmanager
import hashlib
import json

PHASES=('DUE_AUTHORITY','AUTONOMOUS_INTENT','OWNER_EXECUTION','PUBLICATION_OBSERVATION','NARRATIVE_SELECTION')
REALMS=frozenset('WT GT PD CA CL EP LG PA JA PF MM EE BM IP MO SO DT EC CN SP'.split())

def require(ok,message):
    if not ok: raise ValueError(message)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)

def fingerprint(value):
    return hashlib.sha256(canonical(value).encode('ascii')).hexdigest()

@contextmanager
def tx(db):
    require(not db.in_transaction,'nested transaction')
    require(db.execute('PRAGMA foreign_keys').fetchone()==(1,),'foreign keys required')
    db.execute('BEGIN IMMEDIATE')
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise

def instant(tick,phase):
    require(type(tick) is int and 0<=tick<=2**63-1 and phase in PHASES,'invalid instant')
    return tick,PHASES.index(phase)

class Rejected(Exception):
    """Explicit owner business rejection, not an infrastructure/programming error."""

@dataclass(frozen=True)
class Envelope:
    world: str
    schedule: str
    command: str
    realm: str
    kind: str
    version: str
    tick: int
    phase: str
    priority: int
    cause: str | None
    payload: dict

    def body(self):
        return dict(world=self.world,schedule=self.schedule,command=self.command,realm=self.realm,kind=self.kind,
                    version=self.version,tick=self.tick,phase=self.phase,priority=self.priority,cause=self.cause,payload=self.payload)

@dataclass(frozen=True)
class Spec:
    validate: object
    handle: object

class Registry:
    def __init__(self):
        self._specs={}
    def register(self,realm,kind,version,validate,handle):
        key=(realm,kind,version)
        require(realm in REALMS and all(type(x) is str and x for x in (kind,version)),'invalid command identity')
        require(key not in self._specs and callable(validate) and callable(handle),'invalid or duplicate registration')
        self._specs[key]=Spec(validate,handle)
    def resolve(self,e):
        require(isinstance(e,Envelope),'invalid envelope')
        require(all(type(x) is str and x for x in (e.world,e.schedule,e.command,e.realm,e.kind,e.version)),'invalid identifiers')
        instant(e.tick,e.phase)
        require(type(e.priority) is int and -2**31<=e.priority<2**31,'invalid priority')
        require(e.cause is None or (type(e.cause) is str and e.cause),'invalid cause')
        require(type(e.payload) is dict and all(type(k) is str for k in e.payload),'payload must be object')
        canonical(e.payload)
        spec=self._specs.get((e.realm,e.kind,e.version))
        require(spec is not None,'unknown owner command/version')
        require(spec.validate(e.payload) is True,'payload schema rejected')
        return spec

class Kernel:
    def __init__(self,registry):
        self.registry=registry
    def clock(self,db,world):
        row=db.execute('SELECT logical_time,phase FROM world_session WHERE world_id=?',(world,)).fetchone()
        require(row,'unknown world')
        return instant(*row)
    def pending(self,db,world):
        rows=db.execute("""SELECT schedule_id,due_time,phase,priority,sequence FROM scheduled_event
                           WHERE world_id=? AND status='PENDING'""",(world,)).fetchall()
        return sorted(rows,key=lambda x:(*instant(x[1],x[2]),x[3],x[4],x[0]))
    def enqueue(self,db,e):
        require(db.in_transaction,'enqueue requires owner transaction')
        self.registry.resolve(e)
        require(instant(e.tick,e.phase)>self.clock(db,e.world),'schedule not strictly future')
        if e.cause is not None:
            require(db.execute("SELECT 1 FROM domain_fact WHERE world_id=? AND fact_id=?",(e.world,e.cause)).fetchone(),'cause outside world or missing')
        require(not db.execute("SELECT 1 FROM command_receipt WHERE world_id=? AND command_id=?",(e.world,e.command)).fetchone(),'command already terminal')
        seq=db.execute('SELECT coalesce(max(sequence),0)+1 FROM scheduled_event WHERE world_id=?',(e.world,)).fetchone()[0]
        db.execute("""INSERT INTO scheduled_event VALUES(?,?,?,?,?,'PENDING',?,?,?,?,?,?,?)""",
                   (e.world,e.schedule,e.tick,e.phase,e.priority,e.cause,seq,e.command,e.realm,e.kind,e.version,canonical(e.payload)))
    def advance(self,db,world,tick,phase):
        target=instant(tick,phase)
        with tx(db):
            require(target>=self.clock(db,world),'clock regression')
            pending=self.pending(db,world)
            require(not pending or target<=instant(pending[0][1],pending[0][2]),'would skip pending command')
            db.execute("UPDATE world_session SET logical_time=?,phase=? WHERE world_id=?",(tick,phase,world))
    def read(self,db,world,schedule):
        row=db.execute("""SELECT command_id,owner_realm,command_kind,command_version,due_time,phase,priority,
                           causation_fact_id,command_payload,status FROM scheduled_event WHERE world_id=? AND schedule_id=?""",(world,schedule)).fetchone()
        require(row,'unknown scheduled command')
        payload=json.loads(row[8])
        require(canonical(payload)==row[8],'noncanonical persisted payload')
        return Envelope(world,schedule,*row[:8],payload),row[9]
    def dispatch(self,db,world,schedule,fault=False):
        with tx(db):
            e,status=self.read(db,world,schedule)
            spec=self.registry.resolve(e)
            fp=fingerprint(e.body())
            old=db.execute("""SELECT payload_fingerprint,status,reason,committed_at FROM command_receipt
                            WHERE world_id=? AND command_id=?""",(world,e.command)).fetchone()
            if status in ('COMPLETED','REJECTED'):
                expected='APPLIED' if status=='COMPLETED' else 'REJECTED'
                require(old and old[0]==fp and old[1]==expected and old[3]==e.tick,'terminal receipt mismatch')
                return 'REPLAY' if status=='COMPLETED' else 'REPLAY_REJECTED'
            require(status=='PENDING' and old is None,'invalid pending receipt state')
            require(self.clock(db,world)==instant(e.tick,e.phase),'not due')
            pending=self.pending(db,world)
            require(pending and pending[0][0]==schedule,'command violates canonical order')
            db.execute('SAVEPOINT owner_execution')
            try:
                # The receipt is visible only within this transaction until commit.
                db.execute("INSERT INTO command_receipt VALUES(?,?,?,'APPLIED',NULL,?)",(world,e.command,fp,e.tick))
                spec.handle(db,e,self)
                if fault: raise RuntimeError('injected')
                db.execute('RELEASE owner_execution')
                terminal='COMPLETED'
            except Rejected as exc:
                reason=str(exc)
                require(reason and len(reason)<=1024,'invalid rejection reason')
                db.execute('ROLLBACK TO owner_execution')
                db.execute('RELEASE owner_execution')
                db.execute("INSERT INTO command_receipt VALUES(?,?,?,'REJECTED',?,?)",(world,e.command,fp,reason,e.tick))
                terminal='REJECTED'
            db.execute("UPDATE scheduled_event SET status=? WHERE world_id=? AND schedule_id=?",(terminal,world,schedule))
            return 'APPLIED' if terminal=='COMPLETED' else 'REJECTED'
