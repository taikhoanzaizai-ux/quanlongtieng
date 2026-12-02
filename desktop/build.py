"""Rebuild the native Windows x64 GUI launcher with ziglang==0.13.0."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
work=ROOT/'runtime/desktop-build';work.mkdir(parents=True,exist_ok=True)
env={**os.environ,'ZIG_GLOBAL_CACHE_DIR':str(work/'cache-global'),'ZIG_LOCAL_CACHE_DIR':str(work/'cache-local')}
compiler=[sys.executable,'-m','ziglang']
version=(ROOT/'VERSION').read_text(encoding='utf-8').strip()
template=(ROOT/'desktop/app.rc').read_text(encoding='utf-8')
icon=(ROOT/'desktop/app.ico').as_posix()
compiled_resource=work/'app.rc'
compiled_resource.write_text(template.replace('3.1.3',version).replace('3,1,3',version.replace('.',',')).replace('"app.ico"',f'"{icon}"'),encoding='utf-8')
resource=work/'app.res'
subprocess.run([*compiler,'rc','/fo',str(resource),str(compiled_resource)],cwd=ROOT/'desktop',env=env,check=True)
subprocess.run([*compiler,'cc','-target','x86_64-windows-gnu','-municode','-Os','-s',str(ROOT/'desktop/launcher.c'),str(resource),'-lcomctl32','-lshell32','-ladvapi32','-lgdi32','-Wl,/subsystem:windows','-o',str(ROOT/'Quân Auto Lồng Tiếng.exe')],cwd=ROOT,env=env,check=True)
print('Built Windows x64 GUI launcher with icon and version resource.')
