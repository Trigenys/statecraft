"""Export an isolated Godot 4.8 lab APK with two verified native libraries."""
import hashlib,json,os,shutil,subprocess,tempfile,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT/'project'
VERSION='4.8-stable'
def get(asset,path):
    urllib.request.urlretrieve(f'https://github.com/godotengine/godot-builds/releases/download/{VERSION}/{asset}',path)
def main():
    sdk=os.environ['ANDROID_HOME'];java=os.environ['JAVA_HOME']
    config=Path.home()/'.config/godot';config.mkdir(parents=True,exist_ok=True)
    (config/'editor_settings-4.8.tres').write_text('[gd_resource type="EditorSettings" format=3]\n\n[resource]\nexport/android/java_sdk_path = '+json.dumps(java)+'\nexport/android/android_sdk_path = '+json.dumps(sdk)+'\n')
    key=Path.home()/'.android/debug.keystore';key.parent.mkdir(parents=True,exist_ok=True)
    if not key.exists():subprocess.run(['keytool','-genkeypair','-keystore',str(key),'-storepass','android','-keypass','android','-alias','androiddebugkey','-keyalg','RSA','-keysize','2048','-validity','10000','-dname','CN=Statecraft CI Lab'],check=True)
    # Configure the debug key explicitly; throwaway test key only, never production signing.
    p=PROJECT/'export_presets.cfg'
    p.write_text(p.read_text().replace('keystore/debug=""','keystore/debug='+json.dumps(str(key))).replace('keystore/debug_user=""','keystore/debug_user="androiddebugkey"').replace('keystore/debug_password=""','keystore/debug_password="android"'))
    bin=PROJECT/'bin';bin.mkdir(exist_ok=True)
    for target,abi in [('aarch64-linux-android','arm64-v8a'),('x86_64-linux-android','x86_64')]:
        out=bin/abi;out.mkdir(exist_ok=True)
        shutil.copy2(ROOT/'target'/target/'release/libstatecraft_godot_bridge.so',out/'libstatecraft_godot_bridge.so')
    # Packaging-only project: the scripts resolve the bridge through ClassDB at runtime.
    # Do not load the desktop GDExtension into the crashing headless editor.
    manifest=PROJECT/'statecraft.gdextension'
    manifest.write_text('\n'.join(line for line in manifest.read_text().splitlines() if not line.startswith(('linux.','windows.')))+'\n')
    extension_list=PROJECT/'.godot/extension_list.cfg'
    extension_list.parent.mkdir(parents=True,exist_ok=True)
    extension_list.write_text('res://statecraft.gdextension\n',encoding='utf-8')
    with tempfile.TemporaryDirectory() as temp:
        t=Path(temp);editor=t/f'Godot_v{VERSION}_linux.x86_64.zip';templates=t/f'Godot_v{VERSION}_export_templates.tpz'
        get(editor.name,editor);get(templates.name,templates)
        for path,expected in [(editor,'df6cc1aa1dab73ae61bfe9607a4cbcd8e9d8312f1c2792bc7234c2c3bb3b8893'),(templates,'b8469c093e25fab3b78c8e3e12474cd962550116ba363eac7bb83adc9c730c78')]:
            with path.open('rb') as stream:actual=hashlib.file_digest(stream,'sha256').hexdigest()
            if actual!=expected:raise ValueError('Godot official release digest mismatch: '+path.name)
        with zipfile.ZipFile(editor) as z:z.extractall(t)
        engine=t/f'Godot_v{VERSION}_linux.x86_64';engine.chmod(0o755)
        dest=Path.home()/'.local/share/godot/export_templates/4.8.stable';dest.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(templates) as z:
            for name in ('android_debug.apk','android_release.apk'):
                (dest/name).write_bytes(z.read('templates/'+name))
        apk=ROOT/'statecraft-lab.apk'
        # Asset-free lab: explicit extension list; no separate editor import.
        subprocess.run([str(engine),'--headless','--path',str(PROJECT),'--verbose','--export-debug','Android Lab',str(apk)],check=True,timeout=300)
    with zipfile.ZipFile(apk) as z:
        native={}
        for abi in ('arm64-v8a','x86_64'):
            path=f'lib/{abi}/libstatecraft_godot_bridge.so'
            data=z.read(path);assert data[:4]==b'\x7fELF'
            native[abi]=hashlib.sha256(data).hexdigest()
            target={'arm64-v8a':'aarch64-linux-android','x86_64':'x86_64-linux-android'}[abi]
            expected=hashlib.sha256((ROOT/'target'/target/'release/libstatecraft_godot_bridge.so').read_bytes()).hexdigest()
            assert native[abi]==expected,abi
    report={'status':'APK_PACKAGED_ONLY','apk_bytes':apk.stat().st_size,'native_abi_hashes':native,'godot':VERSION,'ndk':'29.0.14206865'}
    (ROOT/'android-package.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
