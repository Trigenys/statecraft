from dataclasses import replace
from qualify_simulation import political_fixture,lift,register_candidate
from qualify_authority_reference import change,RULE_SOURCE
from qualify_transactions import observe
from runtime_reference import tx,Rejected,canonical
from authority_reference import Authority,Competence,Request
from justice_reference import init,open_case,respond,decide,appeal,finalize,enforce,provenance,acknowledge_order,fulfill_order,open_breach,suspend_mandate,open_civil,register_debt,outstanding,collect,open_criminal,execute_sentence,rehabilitate
from prov.model import ProvDocument
from legal_reference import resolve,eligible
from succession_reference import init as init_succession,Plan,vacate,appoint_interim
from succession_situation_reference import view as succession_view,ACTIVE,VACANT,INTERIM
from qualify_economic_reference import entry,balance
def main():
 db=political_fixture()
 try:
  lift(db,'case_file','audit_finding','judgment')
  with tx(db):
   db.execute("INSERT INTO rule_version VALUES('w','authority-law','1',0,30,0,?,'c')",(RULE_SOURCE,))
   db.execute("INSERT INTO territory VALUES('fiction','1','local','Local','LOCAL_ADMINISTRATIVE','2020-01-01',NULL,NULL)")
   db.execute("INSERT INTO link_ma_037_territory_jurisdiction VALUES('fiction','1','local','w','j')")
   for actor in ['judge','appeal','author2','executor','outsider']:
    db.execute("INSERT INTO character VALUES('w',?,'CITIZEN','ALIVE')",(actor,))
   for actor,office in [('a','o'),('judge','x'),('appeal','x'),('executor','x'),('b','o'),('author2','o')]:
    db.execute("INSERT INTO mandate VALUES('w',?,0,29,'ACTIVE',?,?,'1','j',NULL,NULL)",('m-'+actor,actor,office))
    change(db,'m-'+actor,'status-'+actor,'ACTIVE',0,0)
   for actor in ['a','b','judge','appeal']:
    db.execute("INSERT INTO information_recipient VALUES('w',?,'CHARACTER',?,NULL,NULL,NULL,NULL)",('r-'+actor,actor))
   for cid,author,severity in [('first','b',40),('second','author2',80)]:
    db.execute("INSERT INTO publication VALUES('w',?,19,'RESTRICTED')",(cid,))
    data=dict(kind='CHANNEL_REPORT',author=author,incident='fuel',sector='energy',severity=severity)
    if cid=='second':data['verified_loss']=dict(subject='b',beneficiary='outsider',amount=1000,currency='TEST')
    db.execute("INSERT INTO information_claim VALUES('w',?,'REPORT',NULL,?,?,NULL)",(cid,canonical(data),cid))
    for actor in ['a','b','judge','appeal']:
     db.execute("INSERT INTO access_grant VALUES('w',?,19,NULL,?,?,?)",(cid+'-'+actor,canonical(dict(kind='CLAIM_READ')),cid,'r-'+actor))
  for actor in ['a','b','judge','appeal']:
   for cid in ['first','second']:observe(db,'w',actor,cid,20,actor+'-'+cid)
  manifest=db.execute("SELECT manifest_hash FROM country_pack_manifest WHERE pack_id='fiction' AND version='1'").fetchone()[0]
  authority=Authority([Competence('fiction','1',manifest,'authority-law','1',RULE_SOURCE,office,'1',action) for office,action in [('o','INVESTIGATE'),('x','JUDGE'),('x','FINALIZE'),('x','ENFORCE'),('x','DISCIPLINE'),('o','PROPOSE'),('x','REHABILITATE'),('x','VACATE'),('x','APPOINT_INTERIM'),('chief','PROPOSE')]])
  authority.specs.update(Authority([Competence('fiction','1',manifest,'authority-law','1',RULE_SOURCE,'x','1','COLLECT',5000,'TEST')]).specs)
  q=lambda actor,action:Request(actor,'m-'+actor,'c','j','local',action,'authority-law','1')
  evidence=lambda actor:[actor+'-first',actor+'-second']
  init(db)
  init_succession(db)
  def reject(f):
   try:
    with tx(db):f()
   except Rejected:return
   raise AssertionError('expected rejection')
  reject(lambda:open_case(db,authority,'w','bad',q('a','INVESTIGATE'),'b',evidence('outsider')))
  with tx(db):open_case(db,authority,'w','c1',q('a','INVESTIGATE'),'b',evidence('a'))
  reject(lambda:decide(db,authority,'w','c1',q('judge','JUDGE'),evidence('judge'),'REQUEST_CORRECTION'))
  reject(lambda:respond(db,'w','c1','outsider',evidence('b'),'statement'))
  with tx(db):respond(db,'w','c1','b',evidence('b'),'I contest the interpretation.')
  reject(lambda:decide(db,authority,'w','c1',q('judge','JUDGE'),evidence('a'),'REQUEST_CORRECTION'))
  with tx(db):
   decide(db,authority,'w','c1',q('judge','JUDGE'),evidence('judge'),'REQUEST_CORRECTION')
   assert len(ProvDocument.deserialize(content=provenance(db,'w','c1','judge',evidence('judge')),format='json').get_records())>=5
  reject(lambda:enforce(db,authority,'w','c1',q('executor','ENFORCE')))
  reject(lambda:finalize(db,authority,'w','c1',q('judge','FINALIZE'),evidence('judge')))
  with tx(db):appeal(db,'w','c1','b','Request an independent review.')
  reject(lambda:finalize(db,authority,'w','c1',q('judge','FINALIZE'),evidence('judge'),'DISMISS'))
  with tx(db):
   finalize(db,authority,'w','c1',q('appeal','FINALIZE'),evidence('appeal'),'DISMISS')
   assert enforce(db,authority,'w','c1',q('executor','ENFORCE'))=='DISMISS'
   assert db.execute('SELECT count(*) FROM ja_order').fetchone()==(0,)
  with tx(db):
   open_case(db,authority,'w','c2',q('a','INVESTIGATE'),'b',evidence('a'))
   respond(db,'w','c2','b',evidence('b'),'Statement.')
   decide(db,authority,'w','c2',q('judge','JUDGE'),evidence('judge'),'REQUEST_CORRECTION')
   db.execute("UPDATE world_session SET logical_time=22 WHERE world_id='w'")
  reject(lambda:appeal(db,'w','c2','b','Late appeal'))
  with tx(db):
   finalize(db,authority,'w','c2',q('judge','FINALIZE'),evidence('judge'))
   assert enforce(db,authority,'w','c2',q('executor','ENFORCE'))=='REQUEST_CORRECTION'
  reject(lambda:enforce(db,authority,'w','c2',q('executor','ENFORCE')))
  assert db.execute("SELECT count(*) FROM ja_order").fetchone()==(1,)
  assert db.execute("SELECT count(*) FROM judgment").fetchone()==(4,)
  assert db.execute("SELECT count(*) FROM audit_finding WHERE status='DISCREPANCY_NOT_MISCONDUCT'").fetchone()==(2,)
  def norm(id,topic,rank,value,overrides=(),start=0):
   db.execute("INSERT INTO rule_version VALUES('w',?,'1',?,30,20,?,'c')",(id,start,canonical(dict(kind='JA_NORM',topic=topic,rank=rank,value=value,overrides=list(overrides)))))
  with tx(db):
   norm('base','correction_window',10,3);norm('higher','correction_window',20,2)
   norm('exception','correction_window',20,1,['higher'])
   norm('appeal-window','disciplinary_appeal_window',20,1)
   norm('suspension-permitted','disciplinary_suspension',20,1)
   assert resolve(db,'w','c','correction_window',22)==('exception','1',1)
   assert acknowledge_order(db,'w','c2','b')
   assert not acknowledge_order(db,'w','c2','b')
  reject(lambda:open_breach(db,authority,'w','c3',q('a','INVESTIGATE'),'c2','m-b',evidence('a')))
  with tx(db):
   db.execute("UPDATE world_session SET logical_time=23 WHERE world_id='w'")
   open_breach(db,authority,'w','c3',q('a','INVESTIGATE'),'c2','m-b',evidence('a'))
   respond(db,'w','c3','b',evidence('b'),'Explanation of late compliance.')
   decide(db,authority,'w','c3',q('judge','JUDGE'),evidence('judge'),'SUSPEND_MANDATE')
  reject(lambda:suspend_mandate(db,authority,'w','c3',q('executor','DISCIPLINE')))
  with tx(db):
   db.execute("UPDATE world_session SET logical_time=24 WHERE world_id='w'")
   finalize(db,authority,'w','c3',q('judge','FINALIZE'),evidence('judge'))
   assert suspend_mandate(db,authority,'w','c3',q('executor','DISCIPLINE'))
   assert not suspend_mandate(db,authority,'w','c3',q('executor','DISCIPLINE'))
   assert authority.effective_status(db,'w','m-b',24)=='SUSPENDED'
  reject(lambda:authority.check(db,'w',q('b','PROPOSE')))
  with tx(db):
   norm('conflict','correction_window',20,2,['higher'])
  reject(lambda:resolve(db,'w','c','correction_window',24))
  with tx(db):
   norm('civil-window','civil_appeal_window',20,1);norm('civil-cap','civil_restitution_cap',20,800)
   for owner,actor in [('debtor','b'),('victim','outsider')]:
    db.execute("INSERT INTO account_owner VALUES('w',?,'CHARACTER',?,NULL,NULL,NULL,NULL,NULL)",(owner,actor))
    db.execute("INSERT INTO account VALUES('w',?,'TEST','OPEN',?)",(owner,owner))
   db.execute("INSERT INTO account_owner VALUES('w','state','WORLD_COUNTRY',NULL,NULL,NULL,NULL,'c',NULL)")
   db.execute("INSERT INTO account VALUES('w','offset','TEST','OPEN','state')")
   entry(db,'opening-civil',[('debtor','DEBIT',300),('offset','CREDIT',300)],24)
   open_civil(db,authority,'w','civil',q('a','INVESTIGATE'),'b','outsider',evidence('a'))
   respond(db,'w','civil','b',evidence('b'),'I dispute liability.')
   decide(db,authority,'w','civil',q('judge','JUDGE'),evidence('judge'),'RESTITUTION')
  reject(lambda:register_debt(db,authority,'w','civil',q('executor','ENFORCE')))
  with tx(db):
   db.execute("UPDATE world_session SET logical_time=25 WHERE world_id='w'")
   finalize(db,authority,'w','civil',q('judge','FINALIZE'),evidence('judge'))
   assert register_debt(db,authority,'w','civil',q('executor','ENFORCE'))
   assert not register_debt(db,authority,'w','civil',q('executor','ENFORCE'))
   assert outstanding(db,'w','civil')==800
  request=replace(q('executor','COLLECT'),amount=800,currency='TEST')
  reject(lambda:collect(db,authority,'w','civil','bad',request,'victim','debtor',800))
  try:
   with tx(db):collect(db,authority,'w','civil','fault',request,'debtor','victim',800,True)
  except RuntimeError:pass
  else:raise AssertionError('expected rollback')
  assert balance(db,'debtor')==300 and outstanding(db,'w','civil')==800
  with tx(db):
   assert collect(db,authority,'w','civil','pay1',request,'debtor','victim',800)==300
   assert collect(db,authority,'w','civil','pay1',request,'debtor','victim',800)==300
   assert outstanding(db,'w','civil')==500
  reject(lambda:collect(db,authority,'w','civil','pay2',request,'debtor','victim',800))
  with tx(db):
   entry(db,'later-income',[('debtor','DEBIT',600),('offset','CREDIT',600)],25)
   assert collect(db,authority,'w','civil','pay2',request,'debtor','victim',800)==500
   assert outstanding(db,'w','civil')==0 and balance(db,'debtor')==100 and balance(db,'victim')==800
  reject(lambda:collect(db,authority,'w','civil','pay3',request,'debtor','victim',800))
  with tx(db):
   db.execute("INSERT INTO office_definition VALUES('w','chief','1','LOCAL_EXECUTIVE',0,NULL,'c',NULL,NULL)")
   db.execute("INSERT INTO mandate VALUES('w','chief-old',0,29,'ACTIVE','author2','chief','1','j',NULL,NULL)")
   change(db,'chief-old','chief-status','ACTIVE',0,0)
   norm('vacancy-rule','office_vacancy_on_disqualification',20,1)
   norm('interim-rule','interim_term',20,3)
   norm('criminal-window','criminal_appeal_window',20,1)
   norm('criminal-duration','criminal_disqualification_duration',20,2)
   for actor in ['author2']:
    db.execute("INSERT INTO information_recipient VALUES('w',?,'CHARACTER',?,NULL,NULL,NULL,NULL)",('r-'+actor,actor))
   for incident in ['penal','reversed']:
    for n,author in [(1,'b'),(2,'outsider')]:
     cid=incident+str(n)
     db.execute("INSERT INTO publication VALUES('w',?,25,'RESTRICTED')",(cid,))
     data=dict(kind='CHANNEL_REPORT',author=author,incident=incident,sector='energy',severity=80,allegation=dict(subject='author2',offense='TEST_PUBLIC_OFFICE_ABUSE',occurred=25,piece='piece-'+str(n)))
     db.execute("INSERT INTO information_claim VALUES('w',?,'REPORT',NULL,?,?,NULL)",(cid,canonical(data),cid))
     for actor in ['a','author2','judge','appeal']:
      db.execute("INSERT INTO access_grant VALUES('w',?,25,NULL,?,?,?)",(cid+'-'+actor,canonical(dict(kind='CLAIM_READ')),cid,'r-'+actor))
  for incident in ['penal','reversed']:
   for actor in ['a','author2','judge','appeal']:
    for n in [1,2]:observe(db,'w',actor,incident+str(n),25,actor+'-'+incident+str(n))
  ev=lambda actor,incident:[actor+'-'+incident+str(n) for n in [1,2]]
  reject(lambda:open_criminal(db,authority,'w','invalid-crime',q('a','INVESTIGATE'),'author2',evidence('a')))
  with tx(db):
   for id in ['penal','reversed']:
    open_criminal(db,authority,'w',id,q('a','INVESTIGATE'),'author2',ev('a',id))
    respond(db,'w',id,'author2',ev('author2',id),'I contest the allegations.')
    decide(db,authority,'w',id,q('judge','JUDGE'),ev('judge',id),'DISQUALIFY')
   appeal(db,'w','reversed','author2','Independent review requested.')
   finalize(db,authority,'w','reversed',q('appeal','FINALIZE'),ev('appeal','reversed'),'DISMISS')
   assert eligible(db,'w','c','author2',25)
  reject(lambda:execute_sentence(db,authority,'w','reversed',q('executor','ENFORCE')))
  reject(lambda:execute_sentence(db,authority,'w','penal',q('executor','ENFORCE')))
  with tx(db):
   db.execute("UPDATE world_session SET logical_time=26 WHERE world_id='w'")
   finalize(db,authority,'w','penal',q('judge','FINALIZE'),ev('judge','penal'))
   assert execute_sentence(db,authority,'w','penal',q('executor','ENFORCE'))
   assert not execute_sentence(db,authority,'w','penal',q('executor','ENFORCE'))
   assert not eligible(db,'w','c','author2',26) and eligible(db,'w','foreign','author2',26)
   assert succession_view(db,'w','chief-old')['state']==ACTIVE
   assert vacate(db,authority,'w','chief-old','penal',q('executor','VACATE'))
   assert succession_view(db,'w','chief-old')['state']==VACANT
   assert not vacate(db,authority,'w','chief-old','penal',q('executor','VACATE'))
   plan=Plan('c','chief','1','j','interim-rule','1',('author2','a','outsider'))
   assert appoint_interim(db,authority,'w','chief-old','chief-new',q('executor','APPOINT_INTERIM'),plan)
   assert not appoint_interim(db,authority,'w','chief-old','chief-new',q('executor','APPOINT_INTERIM'),plan)
   projection=succession_view(db,'w','chief-old')
   assert projection['state']==INTERIM and len(projection['history'])==2
   assert succession_view(db,'w','chief-old',25)['state']==ACTIVE
   assert succession_view(db,'w','chief-old')==projection
   assert authority.effective_status(db,'w','chief-old',26)=='ENDED'
   assert authority.check(db,'w',replace(q('outsider','PROPOSE'),mandate='chief-new'))['actor']=='outsider'
   db.execute("INSERT INTO election VALUES('w','e',29,30,'OPEN','o','1','fiction','1','seat','authority-law','1')")
  try:register_candidate(db,'e','blocked','author2','INDEPENDENT',None,26)
  except ValueError:pass
  else:raise AssertionError('ineligible candidate accepted')
  reject(lambda:authority.check(db,'w',q('author2','PROPOSE')))
  reject(lambda:rehabilitate(db,authority,'w','penal',q('executor','REHABILITATE')))
  with tx(db):
   db.execute("UPDATE world_session SET logical_time=28 WHERE world_id='w'")
   assert eligible(db,'w','c','author2',28)
   assert authority.check(db,'w',q('author2','PROPOSE'))['actor']=='author2'
   assert rehabilitate(db,authority,'w','penal',q('executor','REHABILITATE'))
   assert not rehabilitate(db,authority,'w','penal',q('executor','REHABILITATE'))
  register_candidate(db,'e','restored','author2','INDEPENDENT',None,28)
  assert db.execute("SELECT status FROM mandate WHERE mandate_id='chief-old'").fetchone()==('ENDED',)
  assert db.execute("SELECT character_038_character_id,valid_interval_to FROM mandate WHERE mandate_id='chief-new'").fetchone()==('outsider',29)
  assert db.execute('SELECT count(*) FROM ja_disqualification').fetchone()==(1,)
  assert succession_view(db,'w','chief-old')['state']==INTERIM
  assert len(succession_view(db,'w','chief-old')['history'])==2
  print('STATECRAFT_JUSTICE_REFERENCE_OK')
 finally:db.close()
if __name__=='__main__':main()
