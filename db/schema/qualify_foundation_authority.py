"""Bounded foundation A: legal source, actor-bound intent and party recognition.
Disposable fixture only. Real country law and actor authentication remain open.
"""
import json
from dataclasses import asdict
from qualify_roots import Checks,CLAUSES,AMENDMENTS,PACK_SOURCE,ACT_SOURCE,country_pin,digest,append_fact,change_party
from qualify_simulation import political_fixture,lift
from qualify_authority_reference import change
from authority_reference import Authority,Competence,Request
from runtime_reference import Registry,Kernel,Envelope,Rejected,tx,require,canonical

def deny(ok,reason):
    if not ok:raise Rejected(reason)

def legal_source(db,world,country,rule,version,tick):
    pin=country_pin(db,world,country)
    row=db.execute("""SELECT source_ref,valid_interval_from,recorded_at FROM rule_version
      WHERE world_id=? AND world_country_034_country_instance_id=? AND rule_id=? AND version=?
      AND valid_interval_from<=? AND (valid_interval_to IS NULL OR valid_interval_to>?) AND recorded_at<=?""",
      (world,country,rule,version,tick,tick,tick)).fetchone()
    deny(row,'NO_EFFECTIVE_RULE')
    source=json.loads(row[0])
    if source.get('kind')=='PACK_CLAUSE':
        clause=CLAUSES.get((*pin,source.get('clause')))
        manifest=db.execute("SELECT manifest_hash FROM country_pack_manifest WHERE pack_id=? AND version=?",pin).fetchone()
        deny(set(source)=={'kind','pack','version','clause'} and (source['pack'],source['version'])==pin and clause and clause['rule']==rule and manifest==(digest(clause),),'PACK_PROVENANCE')
    elif source.get('kind')=='ENACTED_ACT':
        deny(set(source)=={'kind','act','version','clause'} and AMENDMENTS.get((world,country,source['act'],source['version'],source['clause']))==rule,'ACT_SCOPE')
        act=db.execute("SELECT status,effective_at FROM enacted_act WHERE world_id=? AND act_id=? AND version=?",(world,source['act'],source['version'])).fetchone()
        deny(act and act[0]=='EFFECTIVE' and act[1] is not None and act[1]<=min(row[1],row[2],tick),'ACT_PROVENANCE')
    else:raise Rejected('UNKNOWN_RULE_SOURCE')
    return source

def main():
    c=Checks();db=political_fixture()
    try:
        lift(db,'scheduled_event','agent_intent')
        c.ok('original pack source verified',legal_source(db,'w','c','party-law','v1',9)==PACK_SOURCE)
        c.ok('amendment source verified',legal_source(db,'w','c','party-law','v2',20)==ACT_SOURCE)
        c.reject('wrong country source',lambda:legal_source(db,'w','foreign','party-law','v2',20),(Rejected,))
        with tx(db):db.execute("UPDATE enacted_act SET status='ADOPTED' WHERE world_id='w' AND act_id='act'")
        c.reject('non-effective source denied',lambda:legal_source(db,'w','c','party-law','v2',20),(Rejected,))
        with tx(db):db.execute("UPDATE enacted_act SET status='EFFECTIVE' WHERE world_id='w' AND act_id='act'")
        for p in ('p','q'):change_party(db,'w','c',p,'register-'+p,'PENDING',20,register=True)
        with tx(db):
            db.execute("UPDATE world_session SET phase='DUE_AUTHORITY' WHERE world_id='w'")
            # Status-history reference uses its own synthetic legal rule.
            db.execute("INSERT INTO rule_version VALUES('w','authority-law','1',0,40,0,?,'c')",(canonical({'kind':'TEST_HISTORY'}),))
            db.execute("INSERT INTO territory VALUES('fiction','1','local','Local','LOCAL_ADMINISTRATIVE','2020-01-01',NULL,NULL)")
            db.execute("INSERT INTO link_ma_037_territory_jurisdiction VALUES('fiction','1','local','w','j')")
            db.execute("INSERT INTO mandate VALUES('w','ma',0,40,'ACTIVE','a','o','1','j',NULL,NULL)")
            change(db,'ma','a0','ACTIVE',0,0)
        manifest=db.execute("SELECT manifest_hash FROM country_pack_manifest WHERE pack_id='fiction' AND version='1'").fetchone()[0]
        auth=Authority([Competence('fiction','1',manifest,'party-law','v2',canonical(ACT_SOURCE),'o','1','RECOGNIZE_PARTY')])
        req=Request('a','ma','c','j','local','RECOGNIZE_PARTY','party-law','v2')
        reg=Registry()
        def valid(p):return set(p)=={'intent','actor','party'} and all(type(v) is str and bool(v) for v in p.values())
        def check(db,e):
            deny(e.world=='w' and e.payload['actor']==req.actor,'ACTOR_BINDING')
            legal_source(db,e.world,req.country,req.rule,req.version,e.tick)
            auth.check(db,e.world,req)
        def propose(db,e,k):
            check(db,e)
            i=e.payload['intent']; p=e.payload['party']; cid='execute-'+i
            deny(db.execute("SELECT recognition_status,world_country_045_country_instance_id FROM party WHERE world_id=? AND party_id=?",(e.world,p)).fetchone()==('PENDING',req.country),'INVALID_PARTY_STATE')
            action=canonical({'command':cid,'kind':'RecognizeParty','version':'1','request':asdict(req),'party':p})
            db.execute("INSERT INTO agent_intent VALUES(?,?,'PROPOSED',?,?,?)",(e.world,i,e.tick+3,action,req.actor))
            k.enqueue(db,Envelope(e.world,cid,cid,'EP','RecognizeParty','1',e.tick+(1 if p=='p' else 2),'OWNER_EXECUTION',0,None,e.payload))
        def execute(db,e,k):
            check(db,e)
            i=e.payload['intent']; p=e.payload['party']
            row=db.execute("SELECT status,expires_at,action_ref,character_031_character_id FROM agent_intent WHERE world_id=? AND intent_id=?",(e.world,i)).fetchone()
            expected=canonical({'command':e.command,'kind':e.kind,'version':e.version,'request':asdict(req),'party':p})
            deny(row and row[0]=='PROPOSED' and e.tick<row[1] and row[2:]==(expected,req.actor),'INTENT_BINDING_OR_EXPIRY')
            party=db.execute("SELECT recognition_status,statute_version,world_country_045_country_instance_id FROM party WHERE world_id=? AND party_id=?",(e.world,p)).fetchone()
            deny(party and party[0]=='PENDING' and party[2]==req.country,'INVALID_PARTY_STATE')
            db.execute("UPDATE party SET recognition_status='RECOGNIZED' WHERE world_id=? AND party_id=?",(e.world,p))
            append_fact(db,e.world,'fact-'+e.command,'EP','PartyRecognitionChanged',dict(id=p,version=party[1],country=req.country,command=e.command,state='RECOGNIZED'),e.tick)
            db.execute("UPDATE agent_intent SET status='RESOLVED' WHERE world_id=? AND intent_id=?",(e.world,i))
        reg.register('CA','ProposeRecognition','1',valid,propose);reg.register('EP','RecognizeParty','1',valid,execute)
        k=Kernel(reg)
        with tx(db):
            for p in ('p','q'):
                k.enqueue(db,Envelope('w','propose-'+p,'propose-'+p,'CA','ProposeRecognition','1',20,'OWNER_EXECUTION',0,None,{'intent':p,'actor':'a','party':p}))
            k.enqueue(db,Envelope('w','forged','forged','EP','RecognizeParty','1',21,'OWNER_EXECUTION',-1,None,{'intent':'p','actor':'a','party':'q'}))
        k.advance(db,'w',20,'OWNER_EXECUTION')
        for p in ('p','q'):c.ok('proposal '+p,k.dispatch(db,'w','propose-'+p)=='APPLIED')
        c.ok('intent not recognition',db.execute("SELECT recognition_status FROM party ORDER BY party_id").fetchall()==[('PENDING',),('PENDING',)])
        k.advance(db,'w',21,'OWNER_EXECUTION')
        c.ok('forged correlation rejected',k.dispatch(db,'w','forged')=='REJECTED')
        c.reject('interrupted recognition',lambda:k.dispatch(db,'w','execute-p',True),(RuntimeError,))
        c.ok('rollback intent and party',db.execute("SELECT status FROM agent_intent WHERE intent_id='p'").fetchone()==('PROPOSED',) and db.execute("SELECT recognition_status FROM party WHERE party_id='p'").fetchone()==('PENDING',))
        c.ok('recognized under valid authority',k.dispatch(db,'w','execute-p')=='APPLIED')
        c.ok('replay',k.dispatch(db,'w','execute-p')=='REPLAY')
        with tx(db):change(db,'ma','a1','SUSPENDED',22,21)
        k.advance(db,'w',22,'DUE_AUTHORITY')
        with tx(db):db.execute("UPDATE mandate SET status='SUSPENDED' WHERE world_id='w' AND mandate_id='ma'")
        k.advance(db,'w',22,'OWNER_EXECUTION')
        c.ok('revocation blocks pending proposal',k.dispatch(db,'w','execute-q')=='REJECTED')
        c.ok('rejected proposal not recognized',db.execute("SELECT recognition_status FROM party WHERE party_id='q'").fetchone()==('PENDING',))
        c.ok('only successful intent resolved',db.execute("SELECT intent_id,status FROM agent_intent ORDER BY intent_id").fetchall()==[('p','RESOLVED'),('q','PROPOSED')])
        c.ok('FK integrity',not db.execute('PRAGMA foreign_key_check').fetchall())
        return c.items
    finally:db.close()
