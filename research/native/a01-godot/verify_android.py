"""Run the actual exported APK twice, compare mobile state with the sealed Python oracle."""
import hashlib,json,re,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'a01-storage'))
from parity import reference
PACKAGE='org.trigenys.statecraft.lab'
def adb(*args):return subprocess.check_output(['adb',*args],text=True,encoding='utf-8',errors='replace')
def launch(expected):
    adb('logcat','-c')
    adb('shell','monkey','-p',PACKAGE,'-c','android.intent.category.LAUNCHER','1')
    for _ in range(90):
        logs=adb('logcat','-d','-v','brief')
        if 'STATECRAFT_ANDROID_RESULT FAIL' in logs:raise AssertionError(logs[-16000:])
        if 'STATECRAFT_ANDROID_RESULT '+expected in logs:return logs
        time.sleep(2)
    raise AssertionError(logs[-16000:])
def extract(logs,marker):
    return [line.split(marker+' ',1)[1].strip() for line in logs.splitlines() if marker+' ' in line]
def main():
    adb('install','-r',str(ROOT/'statecraft-lab.apk'));adb('shell','pm','clear',PACKAGE)
    first=launch('FIRST_OK')
    adb('shell','am','force-stop',PACKAGE)
    second=launch('REOPEN_OK')
    initial,final=reference()
    assert extract(first,'STATECRAFT_SNAPSHOT')==[initial,*final]
    assert extract(second,'STATECRAFT_REOPEN')==final
    report={'status':'ANDROID_X86_64_EMULATOR_SUBSET_ONLY','abi':adb('shell','getprop','ro.product.cpu.abi').strip(),'sdk':adb('shell','getprop','ro.build.version.sdk').strip(),'sha256_of_matching_snapshots':hashlib.sha256(('\n'.join([initial,*final])+'\n').encode()).hexdigest(),'process_reopen':True,'physical_arm64':'NOT_RUN'}
    (ROOT/'android-smoke.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
