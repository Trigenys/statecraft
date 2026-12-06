"""Actual CLI process playthrough and save/reopen regression, no production data."""
import hashlib,json,pathlib,platform,subprocess,tempfile
here=pathlib.Path(__file__).resolve().parent
root=here.parent.parent
subprocess.run(['cargo','test','--workspace','--locked','--offline'],cwd=root,check=True)
subprocess.run(['cargo','build','--release','--locked','--offline','-p','simulation-cli','--bin','statecraft'],cwd=root,check=True)
exe=root/'target'/'release'/('statecraft.exe' if platform.system()=='Windows' else 'statecraft')
def play(save_dir,commands,resume=False,check=True):
    p=subprocess.run([str(exe),str(save_dir)]+(['--resume'] if resume else []),input='\n'.join(commands)+'\n',text=True,encoding='utf-8',capture_output=True,check=check)
    return p
def state(out): return [x for x in out.splitlines() if x.startswith('STATE day=')][-1]
def main():
    with tempfile.TemporaryDirectory() as d:
        saves=pathlib.Path(d)/'session'
        first=play(saves,['roles','spend 2 1 1','propose 3 1 3000','enact 1 1','vote 3 1 yes','vote 4 1 yes','enact 1 1','appoint 1 6','spend 6 1 1000','spend 3 1 1','schedule 2 1 500 2','save','status','quit']).stdout
        expected0='STATE day=0 version=6 treasury=9000 services=1000 requests=9 rejected=3 cancelled=0 pending=1'
        expected2='STATE day=2 version=7 treasury=8500 services=1500 requests=11 rejected=4 cancelled=0 pending=0'
        assert state(first)==expected0,first
        assert 'RECEIPT Rejected(UnknownBill)' in first and 'RECEIPT Rejected(NoMajority)' in first and 'RECEIPT Rejected(Forbidden)' in first and 'SAVED 1' in first
        assert play(saves,['quit'],check=False).returncode!=0
        second=play(saves,['advance 1','advance 1','spend 2 1 2000','save','timeline','status','quit'],True).stdout
        assert 'LOADED 1' in second and 'SAVED 2' in second and 'RECEIPT Rejected(Ceiling)' in second and state(second)==expected2,second
        assert 'BudgetTransferred { bill: 1, amount: 500 }' in second
        newest=saves/'save-00000000000000000002.bin'; expected=newest.read_bytes()[24:-8]
        third=play(saves,['status','advance 119','schedule 2 1 1 0','vote 3 1 maybe','quit'],True).stdout
        assert 'LOADED 2' in third and state(third)==expected2 and third.count('ERROR ')==3,third
        newest.write_bytes(b'partial')
        (saves/'save-00000000000000000003.tmp').write_bytes(b'interrupted')
        recovered=play(saves,['status','advance 2','spend 2 1 2000','save','status','quit'],True).stdout
        assert 'LOADED 1' in recovered and expected0 in recovered and state(recovered)==expected2 and 'SAVED 4' in recovered,recovered
        actual=(saves/'save-00000000000000000004.bin').read_bytes()[24:-8]
        assert actual==expected
        report=dict(schema=1,platform=platform.platform(),scenario='asteria',final_state=expected2,checkpoint_sha256=hashlib.sha256(actual).hexdigest(),checks={'fresh_session':True,'refused_commands':True,'scheduled_action_replayed':True,'resume_in_new_process':True,'corrupt_latest_fallback':True,'ignore_partial_temp':True,'replayed_state_exact':True,'invalid_inputs':True,'no_accidental_new_game':True},transcripts={'first':first,'second':second,'resumed':third,'recovered':recovered})
        # Both published generations corrupted: fail closed.
        for f in saves.glob('*.bin'): f.write_bytes(b'invalid')
        assert play(saves,['quit'],True,False).returncode!=0
        report['checks']['all_invalid_fail_closed']=True
        text=json.dumps(report,indent=2,ensure_ascii=True)+'\n';(here/'report.json').write_text(text,encoding='utf-8');print(text,end='')
if __name__=='__main__':main()
