import sys,unittest,uuid,types,tempfile,zipfile,json
from pathlib import Path,PureWindowsPath
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import server as s,bootstrap as b,model_assets as assets
class TranslationSetupTests(unittest.TestCase):
 def test_zip_names_are_portable_and_reject_windows_escape_paths(self):
  self.assertIn('\\',str(PureWindowsPath('model/model.bin')))
  rel=assets.translation_member_path('model/model.bin')
  self.assertEqual(rel.parts,('model','model.bin'))
  for name in ('../escape','model/../../escape','/model/model.bin','model\\model.bin','C:/escape','C:escape','//server/share/model.bin','model/model.bin:stream',''):
   with self.subTest(name=name),self.assertRaises(ValueError):assets.translation_member_path(name)
 def test_translation_installs_nested_zip_in_unicode_folder_and_reuses_cache(self):
  calls=[]
  def download(url,path,report):
   calls.append(url)
   with zipfile.ZipFile(path,'w') as z:
    for name,value in {'metadata.json':json.dumps({'from_code':'en','to_code':'vi'}),'model/model.bin':b'weights','model/config.json':b'{}','sentencepiece.model':b'tokenizer'}.items():z.writestr('translate-en_vi-1_9/'+name,value)
  with tempfile.TemporaryDirectory() as folder,patch.object(assets,'download',side_effect=download):
   root=Path(folder)/'Quân Auto Lồng Tiếng'
   dest=assets.ensure_translation(root,lambda text:None)
   self.assertEqual((dest/'model/model.bin').read_bytes(),b'weights')
   self.assertEqual((dest/'sentencepiece.model').read_bytes(),b'tokenizer')
   self.assertEqual(assets.ensure_translation(root,lambda text:None),dest)
   self.assertEqual(len(calls),1)
   self.assertEqual(list(dest.parent.glob('unpack-*')),[])
 def setUp(self):self.jid=uuid.uuid4().hex;s.JOBS[self.jid]={'status':'running'}
 def test_auto_uses_recognized_english_when_ui_source_is_auto(self):
  received=[];fake=types.SimpleNamespace(translate=lambda text:received.append(text) or 'Xin chào')
  original={'start':0,'end':1,'text':'Old Vietnamese draft','original':'Hello','source_language':'en','speaker':'A'}
  with patch.object(s,'LOCAL_TRANSLATOR',fake):result=s.translate_captions([original],'vi',{'engine':'auto','source':'auto'},self.jid)
  self.assertEqual(received,['Hello']);self.assertEqual(result[0]['original'],'Hello');self.assertEqual(result[0]['text'],'Xin chào');self.assertEqual(result[0]['translated_text'],'Xin chào');self.assertEqual(result[0]['speaker'],'A')
 def test_google_failure_falls_back_to_local_for_english_vietnamese(self):
  module=types.SimpleNamespace(translate=lambda *args:(_ for _ in ()).throw(RuntimeError('offline')))
  with patch.dict(sys.modules,{'google_translation':module}),patch.object(s,'LOCAL_TRANSLATOR',types.SimpleNamespace(translate=lambda text:'Bản dịch local')):
   result=s.translate_captions([dict(start=0,end=1,text='Hello',source_language='en')],'vi',{'engine':'google'},self.jid)
  self.assertEqual(result[0]['text'],'Bản dịch local')
 def test_blank_original_is_not_replaced_by_an_old_translation(self):
  with self.assertRaisesRegex(ValueError,'đang trống'):s.translate_captions([dict(start=0,end=1,text='Old draft',original='')],'vi',{'engine':'local'},self.jid)
 def test_caption_roundtrip_keeps_original_not_previous_translation(self):
  caption=s.Caption(start=0,end=1,text='Xin chào',original='Hello',translated_text='Xin chào',source_language='en',target_language='vi',speaker='A')
  self.assertEqual(caption.model_dump()['original'],'Hello')
 def test_launcher_prepares_models_before_starting_server(self):
  calls=[]
  class Session:
   def __init__(self,*a):pass
   def start(self,*a):calls.append('server')
   def stop(self):pass
  with tempfile.TemporaryDirectory() as folder,patch.object(b,'ROOT',Path(folder)),patch.object(b,'check_files'),patch.object(b,'setup_python',return_value=(sys.executable,{})),patch.object(b,'choose_port',return_value=(8765,False)),patch.object(b,'setup_models',side_effect=lambda *a:calls.append('models')),patch.object(b,'ServerSession',Session):
   self.assertEqual(b.main(['--smoke-test','--no-browser']),0)
  self.assertEqual(calls,['models','server'])
 def test_model_setup_uses_same_python_and_visible_progress(self):
  with tempfile.TemporaryDirectory() as folder,patch.object(b,'run_visible') as run:
   log=types.SimpleNamespace(say=lambda text:None);b.setup_models('python-existing',Path(folder),log)
   self.assertEqual(run.call_args.args[0][0],'python-existing');self.assertIn('prepare_models.py',run.call_args.args[0][-1]);run.reset_mock();b.setup_models('python-existing',Path(folder),log,True);run.assert_not_called()
 def test_model_zip_rejects_path_traversal_without_publishing_partial_model(self):
  def bad_download(url,path,report):
   with zipfile.ZipFile(path,'w') as z:z.writestr('pkg/metadata.json',json.dumps({'from_code':'en','to_code':'vi'}));z.writestr('pkg/../../escape.txt','bad')
  with tempfile.TemporaryDirectory() as folder,patch.object(assets,'download',side_effect=bad_download):
   with self.assertRaises(ValueError):assets.ensure_translation(Path(folder),lambda text:None)
   self.assertFalse((Path(folder)/'models/translation/en-vi-1.9').exists());self.assertFalse((Path(folder)/'escape.txt').exists())
if __name__=='__main__':unittest.main()
