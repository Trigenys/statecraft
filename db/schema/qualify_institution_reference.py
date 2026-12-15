"""Run using existing D05 fixtures and authority status history."""
from dataclasses import replace
from qualify_simulation import political_fixture,lift
from qualify_authority_reference import change,RULE_SOURCE
from runtime_reference import tx,Rejected
from authority_reference import Authority,Competence,Request
from institution_reference import init,propose,approve
def main():
 db=political_fixture()
 try:
  lift(db,'scheduled_event')
  with tx(db):
   db.execute("INSERT INTO rule_version VALUES('w','authority-law','1',0,30,0,?,'c')",(RULE_SOURCE,))
   db.execute("INSERT INTO territory VALUES('fiction','1','local','Local','LOCAL_ADMINISTRATIVE','2020-01-01',NULL,NULL)")
   db.execute("INSERT INTO link_ma_037_territory_jurisdiction VALUES('fiction','1','local','w','j')")
   db.executemany("INSERT INTO mandate VALUES('w',?,0,?,'ACTIVE',?,?,'1','j',NULL,NULL)",[('ma',25,'a','o'),('mb',40,'b','x')])
   change(db,'ma','a0','ACTIVE',0,0);change(db,'mb','b0','ACTIVE',0,0)
  manifest=db.execute("SELECT manifest_hash FROM country_pack_manifest WHERE pack_id='fiction' AND version='1'").fetchone()[0]
  a=Authority([Competence('fiction','1',manifest,'authority-law','1',RULE_SOURCE,office,'1',action,limit,cur) for office,action,limit,cur in [('o','PROPOSE',None,None),('x','APPROVE',5000,'TEST')]])
  q=Request('a','ma','c','j','local','PROPOSE','authority-law','1')
  qb=Request('b','mb','c','j','local','APPROVE','authority-law','1',4000,'TEST')
  init(db)
  with tx(db):
   db.execute("INSERT INTO inst_budget VALUES('w','c','local','roads','TEST',6000,0)")
   assert propose(db,a,'w','p1',q,'roads','TEST',4000)
   assert not propose(db,a,'w','p1',q,'roads','TEST',4000)
   assert approve(db,a,'w','p1',qb)
   assert not approve(db,a,'w','p1',qb)
   assert propose(db,a,'w','p2',q,'roads','TEST',4000)
  def reject(f):
   try:
    with tx(db):f()
   except Rejected:return
   raise AssertionError('expected rejection')
  reject(lambda:approve(db,a,'w','p2',qb))
  reject(lambda:approve(db,a,'w','p2',replace(qb,amount=3999)))
  with tx(db):
   db.execute("UPDATE mandate SET status='SUSPENDED' WHERE world_id='w' AND mandate_id='mb'")
   change(db,'mb','b1','SUSPENDED',20,20)
  reject(lambda:approve(db,a,'w','p2',qb))
  assert db.execute('SELECT reserved FROM inst_budget').fetchone()==(4000,)
  assert db.execute("SELECT status FROM inst_decision WHERE id='p2'").fetchone()==('PROPOSED',)
  print('STATECRAFT_INSTITUTION_REFERENCE_OK')
 finally:db.close()
if __name__=='__main__':main()
