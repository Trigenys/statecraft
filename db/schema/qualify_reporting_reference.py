from qualify_simulation import political_fixture,lift
from qualify_transactions import observe,activate,DIMENSIONS
from runtime_reference import tx,canonical,Rejected
from reporting_reference import Reporting,Route,CHANNELS,appraise
from prov.model import ProvDocument
def main():
 db=political_fixture()
 try:
  lift(db,'scheduled_event')
  with tx(db):
   db.execute("UPDATE world_session SET phase='DUE_AUTHORITY' WHERE world_id='w'")
   db.execute("INSERT INTO character VALUES('w','outsider','CITIZEN','ALIVE')")
   db.execute("INSERT INTO publication VALUES('w','source',19,'RESTRICTED')")
   db.execute("INSERT INTO information_claim VALUES('w','source','REPORT',NULL,?,'source',NULL)",(canonical(dict(kind='TEST_SECTOR_REPORT',sector='energy',severity=80)),))
   db.execute("INSERT INTO information_recipient VALUES('w','ra','CHARACTER','a',NULL,NULL,NULL,NULL)")
   db.execute("INSERT INTO access_grant VALUES('w','grant-source',19,NULL,?,'source','ra')",(canonical(dict(kind='CLAIM_READ')),))
  observe(db,'w','a','source',20,'obs-source')
  activate(db,'w','a','activate-a',{d:80 if d=='neuroticism' else 50 for d in DIMENSIONS})
  activate(db,'w','outsider','activate-outsider',{d:20 if d=='neuroticism' else 50 for d in DIMENSIONS})
  with tx(db):
   db.execute("INSERT INTO information_recipient VALUES('w','ro','CHARACTER','outsider',NULL,NULL,NULL,NULL)")
   db.execute("INSERT INTO access_grant VALUES('w','grant-outsider',19,NULL,?,'source','ro')",(canonical(dict(kind='CLAIM_READ')),))
  observe(db,'w','outsider','source',20,'obs-outsider')
  routes=[Route(c,c,'a','energy',('b',) if c!='security' else ('a',),1 if c=='emergency' else 2,80,-30 if c=='administrative' else 10 if c=='media' else 0) for c in sorted(CHANNELS)]
  assert Reporting.valid(dict(route='r',observation='o',incident='i',urgency=1,correction='old')) is True
  assert Reporting.valid(dict(route='r',observation='o',incident='i',urgency=1,correction='')) is False
  routes.extend([Route('profile-a','administrative','a','energy',('b',),1,80,-30,False,True),Route('profile-o','media','outsider','energy',('b',),1,80,-30,False,True)])
  routes.extend([Route('career','administrative','a','energy',('b',),1,80,-30,False,True,True,'b'),Route('review','parliamentary_judicial','outsider','energy',('b',),1,90,0,False,False,False,None,True),Route('review-input','media','a','energy',('outsider',),1,80,-30)])
  engine=Reporting(routes);k=engine.kernel
  with tx(db):
   for c in sorted(CHANNELS):engine.enqueue(db,'w',c,c,'obs-source','fuel',100 if c=='emergency' else 70)
  assert engine.inbox(db,'w','b',20)==[]
  def drain(through):
   while k.pending(db,'w') and k.pending(db,'w')[0][1]<=through:
    schedule,tick,phase,*_=k.pending(db,'w')[0]
    k.advance(db,'w',tick,phase);assert k.dispatch(db,'w',schedule)=='APPLIED'
   k.advance(db,'w',through,'NARRATIVE_SELECTION')
  drain(22)
  assert [r['channel'] for r in engine.inbox(db,'w','b',22)]==['emergency']
  drain(23)
  d=engine.dossier(db,'w','b',23,'fuel')
  assert len(d['reports'])==9 and d['severity_range']==[50,90] and 'security' not in d['channels']
  assert engine.inbox(db,'w','outsider',23)==[]
  assert len(engine.inbox(db,'w','a',23))==1
  with tx(db):
   engine.enqueue(db,'w','correct','administrative','obs-source','fuel',80,'channel-administrative')
  drain(26)
  rows=engine.inbox(db,'w','b',26)
  assert len(rows)==10 and sum(r['superseded'] for r in rows)==1
  assert len(engine.dossier(db,'w','b',26,'fuel')['reports'])==9
  doc=ProvDocument.deserialize(content=engine.provenance(db,'w','b',26),format='json')
  assert len(doc.get_records())>10
  assert 'security' not in engine.provenance(db,'w','b',26)
  assert db.execute("SELECT count(*) FROM information_recipient WHERE world_id='w' AND alt_character_character_id='b'").fetchone()==(1,)
  with tx(db):
   engine.enqueue(db,'w','profile-a','profile-a','obs-source','profile-comparison',70)
   engine.enqueue(db,'w','profile-o','profile-o','obs-outsider','profile-comparison',70)
  drain(28)
  profile=engine.dossier(db,'w','b',28,'profile-comparison')['reports']
  assert len(profile)==2
  scores={x['author']:x['severity'] for x in profile}
  assert scores=={'a':79,'outsider':67},scores
  assert all('traits' not in x and 'bias' not in x and 'stress' not in x for x in profile)
  assert dict(db.execute("SELECT character_id,value FROM character_trait_state WHERE dimension='neuroticism'"))=={'a':80,'outsider':20}
  assert appraise(0,-100,0,0,0,5,5,{d:5 for d in DIMENSIONS})==(0,0,0)
  with tx(db):
   db.execute("INSERT INTO career_goal VALUES('w','career-a','ACTIVE','ENTER_POLITICS','a')")
   db.execute("INSERT INTO goal VALUES('w','goal-a','POLITICAL_ENTRY','ACTIVE',80,'a')")
   db.execute("INSERT INTO relationship VALUES('w','a','b',20,50,90,50,50)")
   engine.enqueue(db,'w','career','career','obs-source','career-case',70)
   engine.enqueue(db,'w','review-input','review-input','obs-source','review-case',70)
  drain(30)
  career=engine.dossier(db,'w','b',30,'career-case')['reports'][0]
  assert career['severity']==70,career
  assert 'patron' not in career and 'goals' not in career
  with tx(db):
   engine.enqueue(db,'w','review','review','obs-outsider','review-case',90)
  drain(32)
  review=engine.dossier(db,'w','b',32,'review-case')['reports'][0]
  assert review['severity']==80 and review['review']=={'count':1,'observed_range':[50,50],'difference':30},review
  assert 'review-input' not in [x['id'] for x in engine.inbox(db,'w','b',32)]
  print('STATECRAFT_MULTICHANNEL_REPORTING_OK')
 finally:db.close()
if __name__=='__main__':main()
