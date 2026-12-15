"""R03 fuel reference and actual candidate journal reconciliation."""
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import sqlite3

from qualify_transactions import fixture,cents
from qualify_simulation import pack,lift
from qualify_roots import Checks
from runtime_reference import tx,require
from economic_reference import Parameters,DEFAULT_OPENING,SECTORS,simulate,sensitivity

def amount(v):
    require(type(v) is int and v>0,'nonpositive money')
    return f'{v//100}.{v%100:02d}'

def entry(db,id,lines,tick=20,*,world='w',currency='TEST'):
    require(db.in_transaction,'owner transaction required')
    require(sum(v for _,side,v in lines if side=='DEBIT')==sum(v for _,side,v in lines if side=='CREDIT'),'unbalanced')
    db.execute('INSERT INTO journal_entry VALUES(?,?,?,?)',(world,id,currency,tick))
    for i,(account,side,value) in enumerate(lines):
        require(side in ('DEBIT','CREDIT') and db.execute("SELECT 1 FROM account WHERE world_id=? AND account_id=? AND currency=? AND status='OPEN'",(world,account,currency)).fetchone(),'bad account')
        db.execute('INSERT INTO posting VALUES(?,?,?,?,?,?)',(world,id,str(i),side,amount(value),account))

def balance(db,account,*,world='w'):
    return sum(cents(v)*(1 if s=='DEBIT' else -1) for s,v in db.execute(
        "SELECT side,amount FROM posting WHERE world_id=? AND account_086_account_id=?",(world,account)))

def seed():
    db=fixture(); pack(db); lift(db,'enterprise','bank')
    with tx(db):
        db.execute("INSERT INTO enterprise VALUES('w','fuel-firm','TEST_FACTORY','TEST_ACTIVE','p','1','t','c')")
        db.execute("INSERT INTO bank VALUES('w','lender','TEST_ACTIVE',NULL,NULL)")
        db.execute("INSERT INTO world_country VALUES('w','foreign','2020-01-01','ACTIVE','p','1')")
        owners=[
          ('household','CHARACTER','a',None,None,None,None,None),
          ('firm','ENTERPRISE',None,None,'fuel-firm',None,None,None),
          ('treasury','WORLD_COUNTRY',None,None,None,None,'c',None),
          ('bank','BANK',None,None,None,'lender',None,None),
          ('external','WORLD_COUNTRY',None,None,None,None,'foreign',None)]
        db.executemany("INSERT INTO account_owner VALUES('w',?,?,?,?,?,?,?,?)",owners)
        for key in SECTORS:
            db.execute("INSERT INTO account VALUES('w',?,'TEST','OPEN',?)",(key,key))
        db.executemany("INSERT INTO account VALUES('w',?,'TEST','OPEN',?)",
           [('opening-offset','treasury'),('bank-loan-asset','bank'),('public-debt-liability','treasury')])
        for sector,v in DEFAULT_OPENING.items():
            entry(db,'open-'+sector,[(sector,'DEBIT',v),('opening-offset','CREDIT',v)])
    return db

def settle(db,id,p,fault=False):
    # Plan is ephemeral; opening cash is derived from the actual PF journal.
    with tx(db):
        require(not db.execute("SELECT 1 FROM journal_entry WHERE world_id='w' AND journal_entry_id=?",(id+'-loan',)).fetchone(),'duplicate loan')
        require(not db.execute("SELECT 1 FROM journal_entry WHERE world_id='w' AND journal_entry_id LIKE ?",(id+'-%',)).fetchone(),'duplicate period')
        opening={s:balance(db,s) for s in SECTORS}
        model=simulate(p,opening)
        require(model['flows'],'empty settlement not supported by this bounded adapter')
        for i,f in enumerate(model['flows']):
            lines=[(f['payee'],'DEBIT',f['amount']),(f['payer'],'CREDIT',f['amount'])]
            if f['kind']=='FUNDED_LOAN':
                lines.extend([('bank-loan-asset','DEBIT',f['amount']),('public-debt-liability','CREDIT',f['amount'])])
            entry(db,id+'-'+f['id'],lines)
            if fault and i==0: raise RuntimeError('injected')
        require({s:balance(db,s) for s in SECTORS}==model['closing_cash'],'journal/model mismatch')
        return model

def model_checks():
    c=Checks(); p=Parameters()
    normal=simulate(replace(p,loss=0),DEFAULT_OPENING)
    crisis=simulate(p,DEFAULT_OPENING)
    c.ok('normal price and demand',normal['price']==100 and normal['physical']['delivered']==100)
    c.ok('crisis produces 60 and imports 40',crisis['physical']['produced']==60 and crisis['physical']['imported']==40)
    c.ok('partial subsidy raises price by uncovered premium',crisis['price']==112)
    c.ok('demand responds and stock reconciles',crisis['physical']['delivered']==94 and crisis['physical']['closing_stock']==6)
    controlled=simulate(replace(p,controlled=True,subsidy_per_import=0),DEFAULT_OPENING)
    c.ok('controlled price does not automatically rise',controlled['price']==100 and controlled['physical']['delivered']==100)
    scarce=simulate(replace(p,controlled=True,import_limit=0),DEFAULT_OPENING)
    c.ok('shortage under fixed price',scarce['physical']['physical_shortage']==40)
    c.ok('realized tax base shrinks under shortage',scarce['tax_collected']<normal['tax_collected'])
    full=simulate(replace(p,subsidy_per_import=60),DEFAULT_OPENING)
    c.ok('full premium subsidy preserves price',full['price']==100 and full['subsidy']==2400)
    c.ok('subsidy costs treasury cash',full['closing_cash']['treasury']<normal['closing_cash']['treasury'])
    loan=simulate(replace(p,loan_request=18000,loan_approved_limit=18000,grant_request=1000,grant_approved_limit=0),DEFAULT_OPENING)
    c.ok('bank reserve constrains actual draw',loan['loan_drawn']==15000 and loan['closing_cash']['bank']==5000)
    c.ok('loan creates equal asset and liability',loan['bank_loan_asset_delta']==loan['public_debt_delta']==15000)
    c.ok('unapproved grant not cash',loan['grant_received']==0)
    grant=simulate(replace(p,grant_request=1200,grant_approved_limit=1000),DEFAULT_OPENING)
    c.ok('grant creates no debt',grant['grant_received']==1000 and grant['public_debt_delta']==0)
    poor=simulate(p,{**DEFAULT_OPENING,'treasury':0})
    c.ok('no unfunded subsidy',poor['subsidy']==0 and poor['price']==124)
    reserve=simulate(replace(p,import_limit=0,opening_stock=30),DEFAULT_OPENING)
    c.ok('existing stock offsets shortage',reserve['physical']['available']==90)
    c.reject('negative loss',lambda:simulate(replace(p,loss=-1),DEFAULT_OPENING))
    c.reject('unsupported fractional money',lambda:simulate(replace(p,base_price=100.5),DEFAULT_OPENING))
    c.reject('invalid tax',lambda:simulate(replace(p,turnover_tax_bps=10001),DEFAULT_OPENING))
    c.ok('deterministic same inputs',crisis==simulate(p,DEFAULT_OPENING))
    runs=sensitivity()
    c.ok('27 distinct sensitivity parameter sets',len(runs)==27)
    c.ok('all sensitivity cases reconcile physical flows',all(x['parameters']['opening_stock']+x['physical']['produced']+x['physical']['imported']==x['physical']['delivered']+x['physical']['closing_stock'] for x in runs))
    c.ok('all sensitivity cases conserve cash',all(sum(x['opening_cash'].values())==sum(x['closing_cash'].values()) and min(x['closing_cash'].values())>=0 for x in runs))
    return c.items,{'normal':normal,'crisis':crisis,'controlled':controlled,'scarce':scarce,'subsidized':full,'funded':loan,'grant':grant,'sensitivity':runs}

def journal_checks():
    c=Checks(); db=seed()
    try:
        p=Parameters(loan_request=4000,loan_approved_limit=4000,grant_request=1000,grant_approved_limit=1000)
        before={s:balance(db,s) for s in SECTORS}
        c.reject('interrupted full economic settlement',lambda:settle(db,'period',p,True),(RuntimeError,))
        c.ok('rollback opening cash unchanged',before=={s:balance(db,s) for s in SECTORS})
        c.ok('rollback no period entries',db.execute("SELECT count(*) FROM journal_entry WHERE journal_entry_id LIKE 'period-%'").fetchone()==(0,))
        actual=settle(db,'period',p)
        c.ok('journal cash equals model',actual['closing_cash']=={s:balance(db,s) for s in SECTORS})
        c.ok('matched debt claims',balance(db,'bank-loan-asset')==4000 and balance(db,'public-debt-liability')==-4000)
        c.ok('tax entry reconciles',db.execute("SELECT amount FROM posting WHERE journal_entry_id='period-tax' AND account_086_account_id='treasury'").fetchone()==(amount(actual['tax_collected']),))
        c.ok('every committed entry balances',all(sum(cents(v)*(1 if s=='DEBIT' else -1) for s,v in db.execute("SELECT side,amount FROM posting WHERE world_id='w' AND journal_entry_id=?",(j,)))==0 for j, in db.execute("SELECT journal_entry_id FROM journal_entry WHERE world_id='w'").fetchall()))
        c.reject('duplicate period refused',lambda:settle(db,'period',p))
        c.ok('failed replay changes no cash',actual['closing_cash']=={s:balance(db,s) for s in SECTORS})
        c.ok('no foreign-key violations',not db.execute('PRAGMA foreign_key_check').fetchall())
        return c.items,actual
    finally: db.close()

if __name__=='__main__':
    lanes={'model':model_checks,'journal':journal_checks}
    p=argparse.ArgumentParser(); p.add_argument('--lot',choices=(*lanes,'all'),default='all'); args=p.parse_args()
    selected=list(lanes) if args.lot=='all' else [args.lot]
    with ThreadPoolExecutor(max_workers=len(selected)) as pool:
        results=dict(zip(selected,pool.map(lambda name:lanes[name](),selected)))
    print(json.dumps({'status':'R03_SYNTHETIC_REFERENCE_ONLY','lots':{k:{'checks':len(v[0]),'results':v[0],'data':v[1]} for k,v in results.items()},'total':sum(len(v[0]) for v in results.values())},indent=2))
