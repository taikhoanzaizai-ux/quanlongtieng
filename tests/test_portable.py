import importlib.util,sys,os,tempfile,unittest,types
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'engine'))
from revoice_paths import configure,portable_environment
spec=importlib.util.spec_from_file_location('portable_bootstrap',ROOT/'engine/bootstrap.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
class PortableTests(unittest.TestCase):
 def test_paths_override_external_caches_and_restore(self):
  old_temp=tempfile.tempdir;old_prefix=sys.pycache_prefix;home=os.environ.get('HOME')
  with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{'HF_HOME':'outside-old-cache','TEMP':'outside-old-temp','ORT_DISABLE_TELEMETRY':'0','HF_HUB_DISABLE_TELEMETRY':'0'}):
   root=Path(d)/'Quân Auto Lồng Tiếng';root.mkdir()
   with portable_environment(root):
    for name,value in configure(root,activate=False).items():
     if name in ('PIP_USER','ORT_DISABLE_TELEMETRY','HF_HUB_DISABLE_TELEMETRY'):continue
     self.assertTrue(Path(value).is_relative_to(root));self.assertTrue(Path(value).is_dir());self.assertEqual(os.environ[name],value)
    self.assertEqual(os.environ['ORT_DISABLE_TELEMETRY'],'1');self.assertEqual(os.environ['HF_HUB_DISABLE_TELEMETRY'],'1');self.assertTrue(Path(tempfile.gettempdir()).is_relative_to(root));self.assertEqual(os.environ.get('HOME'),home)
   self.assertEqual(os.environ['ORT_DISABLE_TELEMETRY'],'0');self.assertEqual(os.environ['HF_HUB_DISABLE_TELEMETRY'],'0');self.assertEqual(os.environ['HF_HOME'],'outside-old-cache');self.assertEqual(tempfile.tempdir,old_temp);self.assertEqual(sys.pycache_prefix,old_prefix)
 def test_child_paths_dont_change_parent_environment(self):
  previous=os.environ.get('TEMP');old_temp=tempfile.tempdir
  with tempfile.TemporaryDirectory() as d:
   values=configure(d,activate=False);self.assertEqual(os.environ.get('TEMP'),previous);self.assertEqual(tempfile.tempdir,old_temp);self.assertIn('PIP_CACHE_DIR',values)
 def test_app_window_has_local_profile(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);program=root/'existing-programs';browser=program/'Microsoft/Edge/Application/msedge.exe';browser.parent.mkdir(parents=True);browser.touch()
   fake_os=types.SimpleNamespace(name='nt',environ={'ProgramFiles':str(program)})
   with patch.object(b,'os',fake_os),patch.object(b.shutil,'which',return_value=None),patch.object(b.subprocess,'Popen') as start:
    self.assertTrue(b.open_app('http://127.0.0.1:8765',root,types.SimpleNamespace(say=lambda x:None)))
   args=start.call_args.args[0];self.assertIn('--app=http://127.0.0.1:8765',args);self.assertIn('--user-data-dir='+str(root/'runtime/browser'),args);self.assertTrue(Path(start.call_args.kwargs['env']['TEMP']).is_relative_to(root))
 def test_local_exports_and_documents(self):
  from fastapi.testclient import TestClient
  spec=importlib.util.spec_from_file_location('portable_server',ROOT/'engine/server.py');s=importlib.util.module_from_spec(spec);sys.modules['portable_server']=s;spec.loader.exec_module(s)
  with tempfile.TemporaryDirectory() as d,patch.object(s,'ROOT',Path(d)):
   c=TestClient(s.APP);r=c.get('/api/output/default');self.assertEqual(r.status_code,200);self.assertEqual(Path(r.json()['path']),Path(d)/'exports')
   for name in ['Dự án.json','Dự án.json','../../CON.txt']:
    r=c.post('/api/local/save',files={'file':(name,b'hello')});self.assertEqual(r.status_code,200);self.assertTrue(Path(r.json()['path']).is_relative_to(Path(d)/'exports'))
   self.assertEqual(len(list((Path(d)/'exports').iterdir())),3);self.assertEqual(c.post('/api/local/save',files={'file':('bad.exe',b'hello')}).status_code,400)
if __name__=='__main__':unittest.main(verbosity=2)
