"""Fictional electoral reference: verified promise outcome -> observed reputation -> bounded poll.
No empirical prediction, political targeting or real-world electoral advice.
"""
import json
from runtime_reference import require,Rejected,canonical,Envelope,fingerprint
from qualify_transactions import access

RULE='test-election'
DDL="""
CREATE TABLE r03_credibility(
 world_id TEXT NOT NULL, observer TEXT NOT NULL, subject TEXT NOT NULL,
 score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100),
 PRIMARY KEY(world_id,observer,subject),
 FOREIGN KEY(world_id,observer) REFERENCES character(world_id,character_id),
 FOREIGN KEY(world_id,subject) REFERENCES character(world_id,character_id)
) STRICT;
CREATE TABLE r03_credibility_revision(
 world_id TEXT NOT NULL, observer TEXT NOT NULL, subject TEXT NOT NULL, outcome_fact TEXT NOT NULL,
 observation_id TEXT NOT NULL, before_score INTEGER NOT NULL CHECK(before_score BETWEEN 0 AND 100),
 after_score INTEGER NOT NULL CHECK(after_score BETWEEN 0 AND 100),
 PRIMARY KEY(world_id,observer,subject,outcome_fact),
 FOREIGN KEY(world_id,observer,subject) REFERENCES r03_credibility(world_id,observer,subject),
 FOREIGN KEY(world_id,outcome_fact) REFERENCES domain_fact(world_id,fact_id),
 FOREIGN KEY(world_id,observation_id,observer) REFERENCES actor_observation(world_id,observation_id,character_030_character_id)
) STRICT;
CREATE TABLE r03_frozen_voter(
 world_id TEXT NOT NULL, election_id TEXT NOT NULL, actor TEXT NOT NULL, base_incumbent INTEGER NOT NULL,
 base_challenger INTEGER NOT NULL, participates INTEGER NOT NULL CHECK(participates IN (0,1)),
 PRIMARY KEY(world_id,election_id,actor),
 FOREIGN KEY(world_id,election_id) REFERENCES election(world_id,election_id),
 FOREIGN KEY(world_id,actor) REFERENCES character(world_id,character_id)
) STRICT;
CREATE TABLE r03_poll_run(
 world_id TEXT NOT NULL, election_id TEXT NOT NULL, command_id TEXT NOT NULL, turnout INTEGER NOT NULL,
 PRIMARY KEY(world_id,election_id),
 FOREIGN KEY(world_id,election_id) REFERENCES election(world_id,election_id),
 FOREIGN KEY(world_id,command_id) REFERENCES command_receipt(world_id,command_id)
) STRICT;
"""
def deny(ok,reason):
    if not ok: raise Rejected(reason)

def install(k,readers,subject):
    readers=tuple(sorted(readers))
    require(len(set(readers))==len(readers),'duplicate readers')
    def enqueue(db,e,k,id,realm,kind,tick,phase,payload,cause=None):
        k.enqueue(db,Envelope(e.world,id,id,realm,kind,'1',tick,phase,0,cause,payload))
    def after_verified(db,e,k,fid,actor):
        require(actor==subject,'unexpected official')
        enqueue(db,e,k,'publish-'+fid,'MO','PublishCommitmentResult',e.tick,'PUBLICATION_OBSERVATION',{'subject':actor},fid)
    def verified(db,e,actor):
        row=db.execute("SELECT source_ref,source_realm FROM domain_fact WHERE world_id=? AND fact_id=?",(e.world,e.cause)).fetchone()
        deny(row and row[1]=='PA','NO_VERIFIED_OUTCOME')
        data=json.loads(row[0]); deny(data.get('event')=='DialogueVerified' and type(data.get('fulfilled')) is bool,'INVALID_OUTCOME')
        state=db.execute("""SELECT d.status,t.status,t.authority_ref_mandate_mandate_id,m.character_038_character_id,o.status
         FROM r03_dialogue d JOIN task t ON t.world_id=d.world_id AND t.task_id=d.task_id
         JOIN mandate m ON m.world_id=t.world_id AND m.mandate_id=t.authority_ref_mandate_mandate_id
         JOIN task_outcome o ON o.world_id=t.world_id AND o.task_081_task_id=t.task_id AND o.proof_fact_fact_id=?
         WHERE d.world_id=? AND d.demand_id=? AND t.task_id=?""",(e.cause,e.world,data['demand'],data['task'])).fetchone()
        expected=('FULFILLED','DONE','VERIFIED') if data['fulfilled'] else ('BREACHED','EXPIRED','REJECTED')
        deny(state and (state[0],state[1],state[4])==expected and state[3]==actor==subject,'ATTRIBUTION_MISMATCH')
        return dict(kind='TEST_COMMITMENT_RESULT',subject=actor,fulfilled=data['fulfilled'],demand=data['demand'])
    def publish(db,e,k):
        data=verified(db,e,e.payload['subject'])
        pid='accountability-'+e.cause
        db.execute("INSERT INTO publication VALUES(?,?,?,'PUBLIC')",(e.world,pid,e.tick))
        db.execute("INSERT INTO information_claim VALUES(?,?,'REPORT',NULL,?,?,?)",(e.world,pid,canonical(data),pid,e.cause))
        for actor in readers:
            enqueue(db,e,k,'read-'+pid+'-'+actor,'MO','ReadCommitmentResult',e.tick+1,'DUE_AUTHORITY',{'actor':actor,'claim':pid},e.cause)
    def read(db,e,k):
        actor=e.payload['actor']; claim=e.payload['claim']
        deny(actor in readers and access(db,e.world,actor,claim,e.tick)=='PUBLIC','NO_ACCESS')
        data=verified(db,e,subject)
        deny(db.execute("SELECT source_ref,source_fact_id FROM information_claim WHERE world_id=? AND claim_id=?",(e.world,claim)).fetchone()==(canonical(data),e.cause),'WRONG_CLAIM')
        deny(db.execute("SELECT 1 FROM character WHERE world_id=? AND character_id=? AND life_status='ALIVE'",(e.world,actor)).fetchone(),'ACTOR_UNAVAILABLE')
        deny(not db.execute("SELECT 1 FROM r03_credibility_revision WHERE world_id=? AND observer=? AND subject=? AND outcome_fact=?",(e.world,actor,subject,e.cause)).fetchone(),'OUTCOME_ALREADY_OBSERVED')
        oid='obs-'+e.command
        db.execute("INSERT INTO actor_observation VALUES(?,?,?,'PUBLIC',?,?,NULL)",(e.world,oid,e.tick,actor,claim))
        db.execute("INSERT INTO memory VALUES(?,?,?,?,?,?)",(e.world,'m-'+oid,e.tick,60,actor,oid))
        before=db.execute("SELECT score FROM r03_credibility WHERE world_id=? AND observer=? AND subject=?",(e.world,actor,subject)).fetchone()
        deny(before,'NO_CREDIBILITY_PROFILE')
        after=max(0,min(100,before[0]+(10 if data['fulfilled'] else -10)))
        db.execute("UPDATE r03_credibility SET score=? WHERE world_id=? AND observer=? AND subject=?",(after,e.world,actor,subject))
        db.execute("INSERT INTO r03_credibility_revision VALUES(?,?,?,?,?,?,?)",(e.world,actor,subject,e.cause,oid,before[0],after))
    def election(db,e,status):
        row=db.execute("SELECT open_at,close_at,status,rule_version_rule_id,rule_version_version FROM election WHERE world_id=? AND election_id=?",(e.world,e.payload['election'])).fetchone()
        deny(row and row[2]==status and row[3:]==(RULE,'1'),'ELECTION_STATE')
        deny(db.execute("SELECT 1 FROM rule_version WHERE world_id=? AND rule_id=? AND version='1' AND valid_interval_from<=? AND (valid_interval_to IS NULL OR valid_interval_to>?)",(e.world,RULE,e.tick,e.tick)).fetchone(),'ELECTION_RULE_INACTIVE')
        return row
    def open_poll(db,e,k):
        row=election(db,e,'SCHEDULED')
        deny(e.tick==row[0],'WRONG_OPENING')
        eid=e.payload['election']
        deny(db.execute("SELECT status FROM electorate_snapshot WHERE world_id=? AND election_id=? AND snapshot_version='s1'",(e.world,eid)).fetchone()==('FROZEN',),'NO_FROZEN_ELECTORATE')
        db.execute("UPDATE election SET status='OPEN' WHERE world_id=? AND election_id=?",(e.world,eid))
        enqueue(db,e,k,'poll-'+eid,'EP','PollFictionalElectorate',e.tick,'OWNER_EXECUTION',{'election':eid})
    def poll(db,e,k):
        row=election(db,e,'OPEN'); eid=e.payload['election']
        deny(row[0]<=e.tick<row[1],'POLL_CLOSED')
        deny(not db.execute("SELECT 1 FROM r03_poll_run WHERE world_id=? AND election_id=?",(e.world,eid)).fetchone(),'ALREADY_POLLED')
        choices=db.execute("""SELECT o.option_id,c.character_050_character_id FROM election_option o
          JOIN link_ma_163_candidacy_election_option l ON l.world_id=o.world_id AND l.right_election_id=o.election_id AND l.right_option_id=o.option_id
          JOIN candidacy c ON c.world_id=l.world_id AND c.candidacy_id=l.left_candidacy_id AND c.election_052_election_id=o.election_id
          JOIN character a ON a.world_id=c.world_id AND a.character_id=c.character_050_character_id AND a.life_status='ALIVE'
          WHERE o.world_id=? AND o.election_id=? AND o.status='ADMISSIBLE' AND c.status='REGISTERED' ORDER BY o.option_id""",(e.world,eid)).fetchall()
        deny(choices==[('challenger','challenger'),('incumbent',subject)],'OPTION_MISMATCH')
        voters=db.execute("""SELECT v.actor,v.base_incumbent,v.base_challenger,v.participates,r.score FROM r03_frozen_voter v
          JOIN character c ON c.world_id=v.world_id AND c.character_id=v.actor AND c.life_status='ALIVE'
          JOIN r03_credibility r ON r.world_id=v.world_id AND r.observer=v.actor AND r.subject=?
          WHERE v.world_id=? AND v.election_id=? ORDER BY v.actor""",(subject,e.world,eid)).fetchall()
        counts={'incumbent':0,'challenger':0}
        for actor,inc,alt,participates,score in voters:
            if not participates:continue
            utility=inc+score-50
            if utility==alt:continue  # explicit fixture tie -> abstention
            counts['incumbent' if utility>alt else 'challenger']+=1
        # Persist only aggregate-sorted anonymous ballots; do not persist a voter-to-ballot map.
        index=0
        for option,n in sorted(counts.items()):
            for _ in range(n):
                index+=1
                db.execute("INSERT INTO ballot VALUES(?,?,'1',?,?,?)",(e.world,eid+'-anonymous-'+str(index),canonical({'kind':'VALID'}),eid,option))
        db.execute("INSERT INTO r03_poll_run VALUES(?,?,?,?)",(e.world,eid,e.command,index))
        enqueue(db,e,k,'close-'+eid,'EP','CertifyFictionalElection',row[1],'DUE_AUTHORITY',{'election':eid})
    def certify(db,e,k):
        row=election(db,e,'OPEN'); eid=e.payload['election']
        deny(e.tick==row[1],'NOT_CLOSING')
        counts=dict(db.execute("SELECT choice_option_option_id,count(*) FROM ballot WHERE world_id=? AND election_055_election_id=? AND json_extract(validity,'$.kind')='VALID' AND weight='1' GROUP BY choice_option_option_id",(e.world,eid)))
        turnout=db.execute("SELECT turnout FROM r03_poll_run WHERE world_id=? AND election_id=?",(e.world,eid)).fetchone()
        deny(turnout and set(counts)<= {'incumbent','challenger'} and sum(counts.values())==turnout[0],'TALLY_MISMATCH')
        inc=counts.get('incumbent',0); alt=counts.get('challenger',0)
        if inc==alt:
            db.execute("UPDATE election SET status='COUNTED' WHERE world_id=? AND election_id=?",(e.world,eid))
            return
        db.execute("INSERT INTO certified_result VALUES(?,?,'r1',?,'CERTIFIED','s1',?,'1')",(e.world,eid,e.tick,RULE))
        for option,n in [('incumbent',inc),('challenger',alt)]:
            db.execute("INSERT INTO result_allocation VALUES(?,?,'r1',?,?,?,?,?,'1')",(e.world,eid,'alloc-'+option,str(n),int(n==max(inc,alt)),option,RULE))
        db.execute("UPDATE election SET status='CERTIFIED' WHERE world_id=? AND election_id=?",(e.world,eid))
    def fields(p,keys):return set(p)==set(keys) and all(type(v) is str and v for v in p.values())
    for realm,kind,keys,fn in [('MO','PublishCommitmentResult',('subject',),publish),('MO','ReadCommitmentResult',('actor','claim'),read),
      ('EP','OpenFictionalElection',('election',),open_poll),('EP','PollFictionalElectorate',('election',),poll),
      ('EP','CertifyFictionalElection',('election',),certify)]:
        k.registry.register(realm,kind,'1',lambda p,keys=keys:fields(p,keys),fn)
    return after_verified
