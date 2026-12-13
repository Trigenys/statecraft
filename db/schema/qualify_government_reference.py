"""Agent integration: three severity paths, explicit information access, no implicit expenditure."""
import json
import sqlite3
from qualify_roots import Checks, canonical
from qualify_simulation import political_fixture,lift
from qualify_authority_reference import change,RULE_SOURCE
from qualify_transactions import observe,knowledge,access
from authority_reference import Authority,Competence,Request
from government_reference import Government,Portfolio
from runtime_reference import Envelope,tx


def main():
    db=political_fixture(); c=Checks()
    try:
        lift(db,'scheduled_event','agent_intent')
        with tx(db):
            db.execute("UPDATE world_session SET phase='DUE_AUTHORITY' WHERE world_id='w'")
            db.execute("INSERT INTO rule_version VALUES('w','authority-law','1',0,30,0,?,'c')",(RULE_SOURCE,))
            db.execute("INSERT INTO territory VALUES('fiction','1','local','Local','LOCAL_ADMINISTRATIVE','2020-01-01',NULL,NULL)")
            db.execute("INSERT INTO link_ma_037_territory_jurisdiction VALUES('fiction','1','local','w','j')")
            db.execute("INSERT INTO mandate VALUES('w','ma',0,25,'ACTIVE','a','o','1','j',NULL,NULL)")
            change(db,'ma','a0','ACTIVE',0,0)
            db.execute("INSERT INTO character VALUES('w','outsider','CITIZEN','ALIVE')")
            db.execute("INSERT INTO information_recipient VALUES('w','ra','CHARACTER','a',NULL,NULL,NULL,NULL)")
            for id,sector,severity in [('low','energy',20),('medium','energy',55),('high','energy',90),('wrong','agriculture',90),('secret','energy',100)]:
                db.execute("INSERT INTO publication VALUES('w',?,19,'RESTRICTED')",(id,))
                db.execute("INSERT INTO information_claim VALUES('w',?,'REPORT',NULL,?,?,NULL)",
                    (id,canonical({'kind':'TEST_SECTOR_REPORT','sector':sector,'severity':severity}),id))
                if id!='secret':
                    db.execute("INSERT INTO access_grant VALUES('w',?,19,NULL,?,?,'ra')",
                        ('g-'+id,canonical({'kind':'CLAIM_READ'}),id))
        manifest=db.execute("SELECT manifest_hash FROM country_pack_manifest WHERE pack_id='fiction' AND version='1'").fetchone()[0]
        a=Authority([Competence('fiction','1',manifest,'authority-law','1',RULE_SOURCE,'o','1','PROPOSE')])
        g=Government(a,[Portfolio(Request('a','ma','c','j','local','PROPOSE','authority-law','1'),'energy','b',40,80)])
        k=g.kernel
        for id in ('low','medium','high','wrong'): observe(db,'w','a',id,20,'obs-'+id)
        c.reject('secret cannot be observed',lambda:observe(db,'w','a','secret',20,'obs-secret'))
        c.ok('executive has no implicit observations',knowledge(db,'w','b',20)==[])
        def enqueue(id,obs,actor='a'):
            with tx(db): k.enqueue(db,Envelope('w',id,'cmd-'+id,'CA','Assess','1',20,'AUTONOMOUS_INTENT',0,None,{'actor':actor,'observation':obs}))
        for id in ('low','medium','high','wrong','secret'): enqueue(id,'obs-'+id)
        enqueue('duplicate','obs-high')
        enqueue('impersonate','obs-high','outsider')
        k.advance(db,'w',20,'AUTONOMOUS_INTENT')
        c.ok('low assessed',k.dispatch(db,'w','low')=='APPLIED')
        c.ok('low monitored without followup',db.execute("SELECT count(*) FROM scheduled_event WHERE owner_realm IN ('PA','MO')").fetchone()==(0,))
        c.ok('medium assessed',k.dispatch(db,'w','medium')=='APPLIED')
        c.reject('interrupted high assessment',lambda:k.dispatch(db,'w','high',True),(RuntimeError,))
        c.ok('interruption no high intent',db.execute("SELECT count(*) FROM agent_intent WHERE json_extract(action_ref,'$.severity')=90").fetchone()==(0,))
        c.ok('high assessed',k.dispatch(db,'w','high')=='APPLIED')
        c.ok('separate local and escalation plans',db.execute("SELECT count(*) FROM scheduled_event WHERE owner_realm IN ('PA','MO')").fetchone()==(2,))
        for id in ('wrong','secret','duplicate','impersonate'):
            c.ok('rejected '+id,k.dispatch(db,'w',id)=='REJECTED')
        c.ok('only three valid intents',db.execute("SELECT count(*) FROM agent_intent").fetchone()==(3,))
        c.ok('before transmission recipient knows nothing',knowledge(db,'w','b',20)==[])
        k.advance(db,'w',20,'OWNER_EXECUTION')
        sid=k.pending(db,'w')[0][0]
        c.ok('local review opened',k.dispatch(db,'w',sid)=='APPLIED')
        c.ok('local case no escalation',db.execute('SELECT count(*) FROM "case"').fetchone()==(1,))
        k.advance(db,'w',20,'PUBLICATION_OBSERVATION')
        sid=k.pending(db,'w')[0][0]
        c.reject('interrupted confidential report',lambda:k.dispatch(db,'w',sid,True),(RuntimeError,))
        c.ok('failed transmission no grant',db.execute("SELECT count(*) FROM publication WHERE publication_id LIKE 'report-%'").fetchone()==(0,))
        c.ok('report transmitted',k.dispatch(db,'w',sid)=='APPLIED')
        c.ok('report replay no duplicate',k.dispatch(db,'w',sid)=='REPLAY')
        pid=db.execute("SELECT publication_id FROM publication WHERE publication_id LIKE 'report-%'").fetchone()[0]
        c.ok('recipient access is not observation',knowledge(db,'w','b',20)==[] and access(db,'w','b',pid,20)=='RESTRICTED')
        c.reject('outsider cannot observe report',lambda:observe(db,'w','outsider',pid,20,'leak'))
        observe(db,'w','b',pid,20,'received')
        c.ok('explicit receipt exposes report only',knowledge(db,'w','b',20)==[(pid,)])
        c.ok('no source grant automatically transferred',access(db,'w','b','high',20) is None)
        c.ok('no financial commitment or payment',db.execute('SELECT count(*) FROM commitment').fetchone()==(0,) and db.execute('SELECT count(*) FROM posting').fetchone()==(0,))
        c.ok('no outstanding intents in successful paths',db.execute("SELECT count(*) FROM agent_intent WHERE status='PROPOSED'").fetchone()==(0,))
        c.ok('queue drained',k.pending(db,'w')==[])
        c.ok('foreign keys intact',not db.execute('PRAGMA foreign_key_check').fetchall())
        print(json.dumps({'sqlite':sqlite3.sqlite_version,'checks':len(c.items),'results':c.items,'status':'GOVERNMENT_REFERENCE_ONLY'},indent=2))
    finally: db.close()

if __name__=='__main__': main()
