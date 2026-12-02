import importlib.util,io,json,socket,sys,tempfile,unittest,types
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
b=load('bootstrap',ROOT/'engine/bootstrap.py')
class BootstrapTests(unittest.TestCase):
 def test_windows_hidden_flags_never_reach_stdout_reconfigure(self):
  calls=[]
  class StrictStream:
   def reconfigure(self,*,encoding,errors):calls.append((encoding,errors))
  log=types.SimpleNamespace(close=lambda:None)
  with patch.object(b,'sys',types.SimpleNamespace(stdout=StrictStream())),patch.object(b,'hidden_process',return_value={'creationflags':0x08000000}),patch.object(b,'Log',return_value=log),patch.object(b,'diagnose',return_value=0):
   self.assertEqual(b._main(['--diagnose']),0)
  self.assertEqual(calls,[('utf-8','replace')])
 def test_port_busy_uses_another_without_killing_process(self):
  with socket.socket() as sock:
   sock.bind(('127.0.0.1',0));sock.listen();port=sock.getsockname()[1]
   with patch.object(b,'read_health',return_value=None):
    selected,running=b.choose_port(ROOT,port,port+1)
   self.assertEqual(selected,port+1);self.assertFalse(running)
 def test_visible_output_and_nonzero_exit(self):
  with tempfile.TemporaryDirectory() as d,redirect_stdout(io.StringIO()) as stdout:
   log=b.Log(d)
   try:
    with self.assertRaises(RuntimeError):b.run_visible([sys.executable,'-u','-c',"print('PIP_ERROR_VISIBLE',flush=True);raise SystemExit(3)"],d,log,Path(d)/'logs/cai_dat.log')
   finally:log.close()
   self.assertIn('PIP_ERROR_VISIBLE',stdout.getvalue());self.assertIn('PIP_ERROR_VISIBLE',(Path(d)/'logs/cai_dat.log').read_text())
 def test_startup_error_preserves_traceback_and_never_opens_browser(self):
  with tempfile.TemporaryDirectory() as d,redirect_stdout(io.StringIO()):
   root=Path(d);(root/'engine').mkdir();(root/'engine/server.py').write_text("raise RuntimeError('STARTUP_SENTINEL')",encoding='utf-8')
   with patch.object(b,'ROOT',root),patch.object(b,'check_files'),patch.object(b,'setup_python',return_value=(sys.executable,{})),patch.object(b,'choose_port',return_value=(0,False)),patch.object(b.webbrowser,'open') as browser:
    code=b.main(['--no-install'])
   self.assertEqual(code,1);browser.assert_not_called();text=(root/'logs/khoi_dong.log').read_text();self.assertIn('STARTUP_SENTINEL',text);self.assertIn('Traceback',text)
 def test_real_server_readiness_before_success(self):
  with tempfile.TemporaryDirectory() as d,redirect_stdout(io.StringIO()):
   log=b.Log(d);session=b.ServerSession(sys.executable,ROOT,log)
   with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
   try:
    result=session.start(port,timeout=25);self.assertEqual(result['service'],'revoice-studio');self.assertEqual(result['boot_id'],session.boot_id)
    from urllib.request import Request,urlopen
    # A request from the same local origin works on the selected alternate port.
    req=Request(f'http://127.0.0.1:{port}/api/rewrite/check',data=b'{}',headers={'Content-Type':'application/json','Origin':f'http://127.0.0.1:{port}'},method='POST')
    # Avoid calling a model/API: validation of invalid input exercises the origin guard.
    req=Request(f'http://127.0.0.1:{port}/api/scenes',data=b'{}',headers={'Content-Type':'application/json','Origin':f'http://127.0.0.1:{port}'},method='POST')
    from urllib.error import HTTPError
    with self.assertRaises(HTTPError) as e:urlopen(req,timeout=3)
    self.assertEqual(e.exception.code,422)
   finally:session.stop();log.close()
 def test_existing_packages_not_reinstalled(self):
  info={'python':'3.11.9','bits':64,'core_error':None,'packages':{name:'1.0' for name in b.ALL}}
  with tempfile.TemporaryDirectory() as d,redirect_stdout(io.StringIO()):
   exe=b.venv_python(d);exe.parent.mkdir(parents=True);exe.write_text('placeholder');log=b.Log(d)
   try:
    with patch.object(b,'probe_python',return_value=info),patch.object(b,'run_visible') as run:
     b.setup_python(d,log)
    run.assert_not_called()
   finally:log.close()
if __name__=='__main__':unittest.main(verbosity=2)
