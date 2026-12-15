"""Import a trusted, qualified GovSim calendar into existing owner scheduling.
The catalog is supplied separately from the result by the trusted caller.
No owner effects are executed here. The kernel retains command authority.
"""
from runtime_reference import Envelope, fingerprint, require

def install_calendar(db,kernel,world,start,pack,result):
    require(db.in_transaction,'calendar outside transaction')
    require(type(start) is int and start>=0,'invalid start')
    require(result['pack']==pack['id'] and result['version']==pack['version'],'pack mismatch')
    require(type(result['seed']) is int and 0<=result['seed']<=2147483647,'invalid seed')
    catalog={a['id']:a for a in pack['archetypes']}
    require(len(catalog)==len(pack['archetypes']),'duplicate archetype')
    entries=result['entries']
    require(result['shortfall']==0 and result['targetCount']==len(entries)
        and pack['minCount']<=len(entries)<=pack['maxCount'],'incomplete calendar')
    ticks=[e['tick'] for e in entries]
    require(all(type(t) is int and pack['firstMin']<=t<=pack['lastTurn'] for t in ticks)
        and ticks==sorted(set(ticks)),'invalid calendar ticks')
    tickset=set(ticks)
    require(not any(t+1 in tickset and t+2 in tickset for t in ticks),'invalid calendar density')
    out=[]
    # Validate entire batch before enqueuing. Caller transaction is authoritative.
    for e in entries:
        a=catalog.get(e['archetype'])
        require(a is not None,'unknown archetype')
        expected=f"{pack['id']}:{pack['version']}:{a['id']}:{e['tick']}"
        require(e['id']==expected and e['deadline']==e['tick']+a['duration']
            and all(e[k]==a[k] for k in ('realm','kind','version')),'calendar contract mismatch')
        identity=fingerprint([world,start,pack['id'],pack['version'],e['id']])
        envelope=Envelope(world,'govsim-'+identity,'govsim-'+identity,a['realm'],a['kind'],a['version'],
            start+e['tick'],'OWNER_EXECUTION',0,None,
            {'id':e['id'],'archetype':a['id'],'deadline':start+e['deadline']})
        kernel.registry.resolve(envelope)
        out.append(envelope)
    for envelope in out:
        row=db.execute('SELECT 1 FROM scheduled_event WHERE world_id=? AND schedule_id=?',(world,envelope.schedule)).fetchone()
        if row:
            require(kernel.read(db,world,envelope.schedule)[0]==envelope,'calendar replay conflict')
        else:
            kernel.enqueue(db,envelope)
    return out
