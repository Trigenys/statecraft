"""Download pinned official Godot, load extension, compare real Rust snapshots with Python oracle."""
import argparse,hashlib,json,os,platform,shutil,subprocess,sys,tempfile,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'a01-storage'))
from parity import reference
GODOT='4.8-stable'
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    windows=platform.system()=='Windows'
    asset=f'Godot_v{GODOT}_'+('win64.exe.zip' if windows else 'linux.x86_64.zip')
    library='statecraft_godot_bridge.dll' if windows else 'libstatecraft_godot_bridge.so'
    source=ROOT/'target/release'/library
    assert source.is_file(),source
    project=ROOT/'project'
    (project/'bin').mkdir(exist_ok=True)
    shutil.copy2(source,project/'bin'/library)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);archive=tmp/asset
        url=f'https://github.com/godotengine/godot-builds/releases/download/{GODOT}/{asset}'
        urllib.request.urlretrieve(url,archive)
        engine_hash=hashlib.sha256(archive.read_bytes()).hexdigest()
        expected='a7e86c1dcbf8a1846f5f26c3d35a2bdd222459b5fc74c52f13f4422941e38001' if windows else 'df6cc1aa1dab73ae61bfe9607a4cbcd8e9d8312f1c2792bc7234c2c3bb3b8893'
        if engine_hash!=expected:raise ValueError('Godot official release digest mismatch')
        with zipfile.ZipFile(archive) as z:z.extractall(tmp)
        if windows:
            candidates=list(tmp.rglob('*console.exe'))
            assert len(candidates)==1,candidates
            engine=candidates[0]
        else:
            engine=tmp/f'Godot_v{GODOT}_linux.x86_64'
            engine.chmod(0o755)
        def run(*cmd):
            result=subprocess.run([str(engine),*cmd],capture_output=True,encoding='utf-8',errors='replace',timeout=120)
            print(result.stdout);print(result.stderr,file=sys.stderr)
            assert result.returncode==0,result.returncode
            return result.stdout
        version=run('--version').strip()
        assert version.startswith('4.8.stable'),version
        # Pure script/scene lab has no imported image/model assets. Register the
        # exact extension explicitly to isolate runtime from editor teardown.
        extension_list=project/'.godot/extension_list.cfg'
        extension_list.parent.mkdir(parents=True,exist_ok=True)
        extension_list.write_text('res://statecraft.gdextension\n',encoding='utf-8')
        print('STATECRAFT_RUNTIME_EXTENSION_LIST',extension_list.read_text().strip())
        output=run('--headless','--path',str(project),'--script','res://smoke.gd','--',str(tmp/'world.sqlite'))
        snapshots=[line.split(' ',1)[1] for line in output.splitlines() if line.startswith('STATECRAFT_SNAPSHOT ')]
        initial,final=reference()
        assert snapshots==[initial,*final],(snapshots,initial,final)
        latency=[int(line.split()[-1]) for line in output.splitlines() if line.startswith('STATECRAFT_PROJECTION_1000_US ')]
        assert len(latency)==1
        report={'status':'GDEXTENSION_HEADLESS_SUBSET_ONLY','godot':version,'engine_archive_sha256':engine_hash,
          'native_library_bytes':source.stat().st_size,'projection_1000_us':latency[0],
          'sha256_of_matching_snapshots':hashlib.sha256(('\n'.join(snapshots)+'\n').encode()).hexdigest(),
          'editor_import_qualified':False,
          'limits':'Headless runtime-only trusted local lab; editor import crash separately open; projection time includes SQLite validation, serialization and FFI. Not frame latency or isolated boundary overhead. No Android export, rendering or production model.'}
        args.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
