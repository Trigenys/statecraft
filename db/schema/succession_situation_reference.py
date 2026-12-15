"""Read-only institutional scenario over existing CL owner records.
No new mandate or legal authority can be created by this projection.
"""
import json
from runtime_reference import require
from situation_reference import Chart

ACTIVE='office.occupied.active'
VACANT='office.continuity.vacant'
INTERIM='office.continuity.interim'
VACANCY=['CL','JA_OFFICE_VACANCY','1']
APPOINT=['CL','CL_INTERIM_APPOINTMENT','1']

def chart():
    return Chart({'office':{'initial':ACTIVE,'states':[ACTIVE,VACANT,INTERIM],
        'rules':[{'from':ACTIVE,'to':VACANT,'trigger':VACANCY},
                 {'from':VACANT,'to':INTERIM,'trigger':APPOINT}]}})

def view(db,world,mandate,as_of=None):
    """Project committed owner history by world and original mandate.
    May also be called inside the owner transaction to observe its prospective view.
    """
    target=db.execute('SELECT valid_interval_from FROM mandate WHERE world_id=? AND mandate_id=?',(world,mandate)).fetchone()
    require(target,'unknown mandate')
    now=db.execute('SELECT logical_time FROM world_session WHERE world_id=?',(world,)).fetchone()
    require(now is not None,'unknown world')
    if as_of is None: as_of=now[0]
    require(type(as_of) is int and target[0]<=as_of<=now[0],'invalid historical instant')
    events=db.execute("""SELECT f.fact_id,f.commit_sequence,f.occurred_at,f.source_ref,'vacancy',v.case_id,v.mandate
      FROM cl_vacancy v JOIN domain_fact f ON f.world_id=v.world AND f.fact_id=v.fact
      WHERE v.world=? AND v.mandate=? AND f.source_realm='CL' AND f.occurred_at<=?
      UNION ALL
      SELECT f.fact_id,f.commit_sequence,f.occurred_at,f.source_ref,'interim',i.previous,i.mandate
      FROM cl_interim i JOIN domain_fact f ON f.world_id=i.world AND f.fact_id=i.fact
      WHERE i.world=? AND i.previous=? AND f.source_realm='CL' AND f.occurred_at<=?
      ORDER BY 2""",(world,mandate,as_of,world,mandate,as_of)).fetchall()
    c=chart(); state=c.initial(); history=[]
    for fid,seq,at,raw,kind,related,mid in events:
        body=json.loads(raw)
        trigger=VACANCY if kind=='vacancy' else APPOINT
        require(body['event']==trigger[1] and body['mandate']==mid and body['related']==related
            and body['effective']==at and body['status']==('ENDED' if kind=='vacancy' else 'ACTIVE'),
            'owner fact mismatch')
        after=c.step(state,trigger,0)
        require(after!=state,'invalid succession chronology')
        state=after
        history.append(dict(fact=fid,at=at,sequence=seq,state=state['office']))
    return dict(world=world,mandate=mandate,as_of=as_of,state=state['office'],history=history)
