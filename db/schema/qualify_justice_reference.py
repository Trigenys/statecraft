from dataclasses import replace
from qualify_simulation import political_fixture,lift
from qualify_authority_reference import change,RULE_SOURCE
from qualify_transactions import observe
from runtime_reference import tx,Rejected,canonical
from authority_reference import Authority,Competence,Request
from justice_reference import init,open_case,respond,decide,appeal,finalize,enforce,provenance
from prov.model import ProvDocument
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
   for actor,office in [('a','o'),('judge','x'),('appeal','x'),('executor','x')]:
    db.execute("INSERT INTO mandate VALUES('w',?,0,29,'ACTIVE',?,?,'1','j',NULL,NULL)",('m-'+actor,actor,office))
    change(db,'m-'+actor,'status-'+actor,'ACTIVE',0,0)
   for actor in ['a','b','judge','appeal']:
    db.execute("INSERT INTO information_recipient VALUES('w',?,'CHARACTER',?,NULL,NULL,NULL,NULL)",('r-'+actor,actor))
   for cid,author,severity in [('first','b',40),('second','author2',80)]:
    db.execute("INSERT INTO publication VALUES('w',?,19,'RESTRICTED')",(cid,))
    data=dict(kind='CHANNEL_REPORT',author=author,incident='fuel',sector='energy',severity=severity)
    db.execute("INSERT INTO information_claim VALUES('w',?,'REPORT',NULL,?,?,NULL)",(cid,canonical(data),cid))
    for actor in ['a','b','judge','appeal']:
     db.execute("INSERT INTO access_grant VALUES('w',?,19,NULL,?,?,?)",(cid+'-'+actor,canonical(dict(kind='CLAIM_READ')),cid,'r-'+actor))
  for actor in ['a','b','judge','appeal']:
   for cid in ['first','second']:observe(db,'w',actor,cid,20,actor+'-'+cid)
  manifest=db.execute("SELECT manifest_hash FROM country_pack_manifest WHERE pack_id='fiction' AND version='1'").fetchone()[0]
  authority=Authority([Competence('fiction','1',manifest,'authority-law','1',RULE_SOURCE,office,'1',action) for office,action in [('o','INVESTIGATE'),('x','JUDGE'),('x','FINALIZE'),('x','ENFORCE')]])
  q=lambda actor,action:Request(actor,'m-'+actor,'c','j','local',action,'authority-law','1')
  evidence=lambda actor:[actor+'-first',actor+'-second']
  init(db)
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
  print('STATECRAFT_JUSTICE_REFERENCE_OK')
 finally:db.close()
if __name__=='__main__':main()
