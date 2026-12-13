"""Bounded administrative agents. Decisions use observed reports, never global economic state.
Research reference; configured routing is fictional and not a national hierarchy.
"""
from dataclasses import dataclass, asdict, replace
import json
from runtime_reference import Registry, Kernel, Envelope, Rejected, require, canonical, fingerprint
from causal_reference import EventRegistry, PolicyRegistry, Plan
from authority_reference import Request
from qualify_transactions import access


@dataclass(frozen=True)
class Portfolio:
    request: Request
    sector: str
    recipient: str
    local_threshold: int
    escalation_threshold: int


class Government:
    def __init__(self,authority,portfolios,kernel=None,on_transmit=None):
        self.on_transmit=on_transmit
        self.authority=authority
        self.portfolios={p.request.actor:p for p in portfolios}
        require(len(self.portfolios)==len(portfolios),'duplicate portfolio')
        for p in portfolios:
            require(0<=p.local_threshold<p.escalation_threshold<=100,'invalid thresholds')
        self.events=EventRegistry()
        self.events.register('CA','AdministrativeAssessment','1','Assess',self.verify_assessment)
        self.policies=PolicyRegistry(self.events)
        self.policies.register('local-review','1',('CA','AdministrativeAssessment','1'),self.local_plan)
        self.policies.register('escalate-report','1',('CA','AdministrativeAssessment','1'),self.report_plan)
        commands=Registry() if kernel is None else kernel.registry
        commands.register('CA','Assess','1',self.valid_input,self.assess)
        commands.register('PA','OpenReview','1',self.valid_followup,self.open_review)
        commands.register('MO','TransmitReport','1',self.valid_followup,self.transmit)
        self.kernel=Kernel(commands) if kernel is None else kernel

    @staticmethod
    def valid_input(p):
        return set(p)=={'actor','observation'} and all(type(v) is str and v for v in p.values())

    @staticmethod
    def valid_followup(p):
        return set(p)=={'actor','intent'} and all(type(v) is str and v for v in p.values())

    def portfolio(self,actor):
        p=self.portfolios.get(actor)
        if p is None: raise Rejected('NO_PORTFOLIO')
        return p

    def observed(self,db,e,actor,obs):
        row=db.execute("""SELECT c.claim_id,c.source_ref,o.observed_at,p.published_at
          FROM actor_observation o JOIN information_claim c ON c.world_id=o.world_id AND c.claim_id=o.claim_claim_id
          JOIN publication p ON p.world_id=c.world_id AND p.publication_id=c.publication_123_publication_id
          WHERE o.world_id=? AND o.observation_id=? AND o.character_030_character_id=?
          AND o.observed_at<=? AND p.published_at<=o.observed_at""",(e.world,obs,actor,e.tick)).fetchone()
        if not row or not access(db,e.world,actor,row[0],row[2]):
            raise Rejected('NO_AUTHORIZED_OBSERVATION')
        data=json.loads(row[1])
        if not (type(data) is dict and set(data)=={'kind','sector','severity'} and data['kind']=='TEST_SECTOR_REPORT'
            and type(data['severity']) is int and 0<=data['severity']<=100 and type(data['sector']) is str):
            raise Rejected('UNSUPPORTED_REPORT')
        return row[0],data

    def assess(self,db,e,k):
        actor=e.payload['actor']; p=self.portfolio(actor)
        self.authority.check(db,e.world,p.request)
        claim,data=self.observed(db,e,actor,e.payload['observation'])
        if data['sector']!=p.sector: raise Rejected('OUTSIDE_PORTFOLIO')
        severity=data['severity']
        choice='ESCALATE' if severity>=p.escalation_threshold else 'LOCAL_REVIEW' if severity>=p.local_threshold else 'MONITOR'
        # Same observation can be assessed only once under this bounded edition.
        iid='intent-'+fingerprint(dict(world=e.world,actor=actor,observation=e.payload['observation'],edition='1'))
        if db.execute("SELECT 1 FROM agent_intent WHERE world_id=? AND intent_id=?",(e.world,iid)).fetchone():
            raise Rejected('ALREADY_ASSESSED')
        source=dict(actor=actor,observation=e.payload['observation'],claim=claim,sector=p.sector,
                    severity=severity,choice=choice,intent=iid)
        db.execute("INSERT INTO agent_intent VALUES(?,?,?,?,?,?)",(e.world,iid,'RESOLVED' if choice=='MONITOR' else 'PROPOSED',e.tick+2,canonical(source),actor))
        event=self.events.emit(db,k,e,'fact-'+iid,'AdministrativeAssessment','1',source)
        self.policies.route(db,k,event)

    @staticmethod
    def verify_assessment(db,e,source):
        return source.get('actor')==e.payload['actor'] and source.get('observation')==e.payload['observation'] and db.execute(
            "SELECT action_ref FROM agent_intent WHERE world_id=? AND intent_id=? AND character_031_character_id=?",
            (e.world,source.get('intent'),source.get('actor'))).fetchone()==(canonical(source),)

    @staticmethod
    def local_plan(f):
        return [Plan('review','PA','OpenReview','1',{'actor':f.source['actor'],'intent':f.source['intent']},0,'OWNER_EXECUTION')] if f.source['choice']=='LOCAL_REVIEW' else []

    @staticmethod
    def report_plan(f):
        return [Plan('report','MO','TransmitReport','1',{'actor':f.source['actor'],'intent':f.source['intent']},0,'PUBLICATION_OBSERVATION')] if f.source['choice']=='ESCALATE' else []

    def pending_intent(self,db,e,choice):
        actor=e.payload['actor']; p=self.portfolio(actor)
        self.authority.check(db,e.world,p.request)
        row=db.execute("SELECT status,expires_at,action_ref FROM agent_intent WHERE world_id=? AND intent_id=? AND character_031_character_id=?",
                       (e.world,e.payload['intent'],actor)).fetchone()
        if not row or row[0]!='PROPOSED' or row[1]<e.tick: raise Rejected('INTENT_NOT_PENDING')
        data=json.loads(row[2])
        if data['choice']!=choice: raise Rejected('INTENT_ACTION_MISMATCH')
        if e.cause!='fact-'+e.payload['intent']: raise Rejected('INTENT_CAUSE_MISMATCH')
        return p,data

    def open_review(self,db,e,k):
        p,data=self.pending_intent(db,e,'LOCAL_REVIEW')
        db.execute("INSERT INTO \"case\" VALUES(?,?,'SERVICE_REQUEST','OPEN',?)",
                   (e.world,'case-'+data['intent'],e.tick))
        db.execute("UPDATE agent_intent SET status='RESOLVED' WHERE world_id=? AND intent_id=?",(e.world,data['intent']))

    def transmit(self,db,e,k):
        p,data=self.pending_intent(db,e,'ESCALATE')
        # Named recipient is an explicitly configured route, not a discovery of the hierarchy.
        if not db.execute("SELECT 1 FROM character WHERE world_id=? AND character_id=? AND life_status='ALIVE'",(e.world,p.recipient)).fetchone():
            raise Rejected('RECIPIENT_UNAVAILABLE')
        pid='report-'+data['intent']
        rid='recipient-'+pid
        db.execute("INSERT INTO publication VALUES(?,?,?,'RESTRICTED')",(e.world,pid,e.tick))
        db.execute("INSERT INTO information_claim VALUES(?,?,'REPORT',NULL,?,?,?)",
                   (e.world,pid,canonical({'kind':'TEST_SECTOR_REPORT','sector':data['sector'],'severity':data['severity']}),pid,e.cause))
        db.execute("INSERT INTO information_recipient VALUES(?,?,'CHARACTER',?,NULL,NULL,NULL,NULL)",(e.world,rid,p.recipient))
        db.execute("INSERT INTO access_grant VALUES(?,?,?,NULL,?,?,?)",
                   (e.world,'grant-'+pid,e.tick,canonical({'kind':'CLAIM_READ'}),pid,rid))
        db.execute("UPDATE agent_intent SET status='RESOLVED' WHERE world_id=? AND intent_id=?",(e.world,data['intent']))
        if self.on_transmit is not None: self.on_transmit(db,e,k,pid,p.recipient)
