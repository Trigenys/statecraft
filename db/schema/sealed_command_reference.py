"""Research-only strict wire profile and persistent scheduling seal.
Not an authentication mechanism: a privileged writer can modify both rows.
Existing reference kernel remains available for earlier fixtures.
"""
from runtime_reference import Registry,Kernel,require,canonical,fingerprint

PROFILE='statecraft-ascii-int64-v1'
DDL="""
CREATE TABLE r03_command_seal(
 world_id TEXT NOT NULL, schedule_id TEXT NOT NULL, profile TEXT NOT NULL,
 digest TEXT NOT NULL CHECK(length(digest)=64),
 PRIMARY KEY(world_id,schedule_id),
 FOREIGN KEY(world_id,schedule_id) REFERENCES scheduled_event(world_id,schedule_id)
) STRICT;
"""

def wire_value(value,depth=0):
    require(depth<=16,'wire nesting limit')
    if value is None or type(value) is bool:return
    if type(value) is int:
        require(-2**63<=value<=2**63-1,'wire integer range')
        return
    if type(value) is str:
        require(len(value)<=4096 and all(32<=ord(c)<=126 for c in value),'wire ASCII string')
        return
    if type(value) is list:
        require(len(value)<=256,'wire array limit')
        for x in value:wire_value(x,depth+1)
        return
    if type(value) is dict:
        require(len(value)<=256 and all(type(k) is str and bool(k) for k in value),'wire object keys')
        for k,v in value.items():
            wire_value(k,depth+1);wire_value(v,depth+1)
        return
    raise ValueError('unsupported wire value')

def wire(value):
    wire_value(value)
    body=canonical(value)
    require(len(body)<=65536,'wire size limit')
    return body

class StrictRegistry(Registry):
    def resolve(self,e):
        spec=super().resolve(e)
        wire(e.body())
        return spec

class SealedKernel(Kernel):
    def __init__(self,registry):
        require(isinstance(registry,StrictRegistry),'strict registry required')
        super().__init__(registry)
    def digest(self,db,e):
        row=db.execute("SELECT sequence FROM scheduled_event WHERE world_id=? AND schedule_id=?",(e.world,e.schedule)).fetchone()
        require(row and type(row[0]) is int and row[0]>0,'invalid schedule sequence')
        body=dict(profile=PROFILE,sequence=row[0],envelope=e.body())
        wire(body)
        return fingerprint(body)
    def enqueue(self,db,e):
        super().enqueue(db,e)
        db.execute("INSERT INTO r03_command_seal VALUES(?,?,?,?)",(e.world,e.schedule,PROFILE,self.digest(db,e)))
    def read(self,db,world,schedule):
        e,status=super().read(db,world,schedule)
        self.registry.resolve(e)
        seal=db.execute("SELECT profile,digest FROM r03_command_seal WHERE world_id=? AND schedule_id=?",(world,schedule)).fetchone()
        require(seal==(PROFILE,self.digest(db,e)),'missing or changed schedule seal')
        require(status in ('PENDING','COMPLETED','REJECTED'),'unsupported sealed schedule status')
        if status!='PENDING':
            expected='APPLIED' if status=='COMPLETED' else 'REJECTED'
            require(db.execute("SELECT payload_fingerprint,status,committed_at FROM command_receipt WHERE world_id=? AND command_id=?",(world,e.command)).fetchone()==(fingerprint(e.body()),expected,e.tick),'terminal state mismatch')
        return e,status
    def pending(self,db,world):
        # Fail closed on tampering even if a different row would otherwise execute first.
        for sid, in db.execute("SELECT schedule_id FROM scheduled_event WHERE world_id=?",(world,)).fetchall():
            self.read(db,world,sid)
        return super().pending(db,world)
