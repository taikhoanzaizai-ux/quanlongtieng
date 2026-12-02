import importlib.util,json,sys,unittest,uuid,shutil,tempfile,types,io
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('server',ROOT/'engine/server.py');s=importlib.util.module_from_spec(spec);sys.modules['server']=s;spec.loader.exec_module(s)
class EditorTests(unittest.TestCase):
 def setUp(self):self.jid=uuid.uuid4().hex;s.JOBS[self.jid]={'status':'running'};self.files=[]
 def tearDown(self):
  for p in self.files:p.unlink(missing_ok=True)
 def make(self,ext):p=s.newpath(ext);self.files.append(p);return p
 def test_timeline_render_layers_offsets_and_folder(self):
  sample=self.make('.mp4');shutil.copy(ROOT/'dist/demo.mp4',sample)
  audio=self.make('.wav');s.run(['-f','lavfi','-i','sine=frequency=660:sample_rate=48000','-t','3',audio])
  image=self.make('.png');Image.new('RGB',(100,100),'red').save(image)
  with tempfile.TemporaryDirectory() as folder:
   token='test';s.OUTPUT_FOLDERS[token]=Path(folder)
   b=s.EditRequest(ratio='original',output_folder=token,output_name='Test video',style=s.SubtitleStyle(enabled=False),clips=[s.EditClip(id='base',kind='video',media=sample.name,start=0,source_in=3,duration=2,track=0,volume=0),s.EditClip(id='voice',kind='audio',media=audio.name,start=.5,source_in=.2,duration=1,track=50,volume=.5,role='voice'),s.EditClip(id='music',kind='audio',media=audio.name,start=0,source_in=0,duration=2,track=60,volume=.1,role='music'),s.EditClip(id='image',kind='image',media=image.name,start=.7,duration=.8,track=1,x=0,y=0,width=20,height=20),s.EditClip(id='text',kind='text',start=1,duration=1,track=2,text='Timeline OK',x=50,y=50)])
   result=s.render_edit(b,self.jid);out=s.media(result['id']);self.files.append(out)
   self.assertTrue(Path(result['saved_path']).is_file());self.assertAlmostEqual(s.metadata(out)['duration'],2,delta=.15)
   for time,red in [(0.3,False),(1,True),(1.8,False)]:
    frame=self.make('.png');s.run(['-ss',time,'-i',out,'-frames:v','1',frame]);im=Image.open(frame).convert('RGB');r,g,blue=im.getpixel((100,15));self.assertEqual(r>220 and g<50 and blue<50,red)
   duplicate=s.save_output_copy(out,token,'Test video');self.assertNotEqual(duplicate,result['saved_path'])
 def test_asr_preserved_when_translation_fails_and_vad_retry(self):
  audio=self.make('.wav');s.run(['-f','lavfi','-i','sine=frequency=440:sample_rate=16000','-t','1',audio])
  class FakeWhisper:
   def transcribe(self,*args,**kw):
    info=types.SimpleNamespace(language='en')
    if kw['vad_filter']:return iter([]),info
    return iter([types.SimpleNamespace(start=0,end=.8,text='Hello world.')]),info
  module=types.ModuleType('faster_whisper');module.WhisperModel=lambda *a,**k:FakeWhisper()
  with patch.dict(sys.modules,{'faster_whisper':module}),patch.object(s,'WHISPER',None),patch.object(s,'translate_captions',side_effect=RuntimeError('Translator offline')):
   result=s.recognize(s.Transcribe(video=audio.name,whisper_model='base'),self.jid)
  self.assertFalse(result['translated']);self.assertEqual(result['captions'][0]['text'],'Hello world.');self.assertIn('Translator offline',result['warnings'][0])
  recovery=s.DATA/(audio.stem+'-captions.json');self.files.append(recovery);self.assertTrue(recovery.exists())
 def test_api_errors_do_not_expose_keys(self):
  err=HTTPError('https://example.invalid',429,'Quota',{},io.BytesIO(json.dumps({'error':{'code':'insufficient_quota','message':'No credits for sk-secret-test'}}).encode()))
  text=s.provider_error(err,'sk-secret-test');self.assertIn('insufficient_quota',text);self.assertNotIn('sk-secret-test',text)
 def test_openai_asr_multipart_and_timestamp_result(self):
  audio=self.make('.wav');s.run(['-f','lavfi','-i','sine=frequency=440:sample_rate=16000','-t','1',audio])
  from unittest.mock import MagicMock
  opener=MagicMock();opener.open.return_value.__enter__.return_value=io.BytesIO(json.dumps({'language':'english','segments':[{'start':.1,'end':.8,'text':'Hello'}]}).encode())
  with patch('urllib.request.build_opener',return_value=opener):
   captions,language=s.transcribe_openai(audio,'auto','dummy-asr-key',self.jid)
  req=opener.open.call_args.args[0]
  self.assertEqual(req.full_url,'https://api.openai.com/v1/audio/transcriptions')
  self.assertIn(b'whisper-1',req.data);self.assertIn(b'timestamp_granularities[]',req.data)
  self.assertEqual(captions[0]['start'],.1);self.assertEqual(captions[0]['text'],'Hello')
 def test_autosub_uses_delayed_trimmed_voice_without_music(self):
  import wave,array,math
  audio=self.make('.wav');s.run(['-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-t','2',audio])
  b=s.EditASR(style=s.SubtitleStyle(enabled=False),clips=[s.EditClip(id='voice',kind='audio',media=audio.name,start=.5,source_in=.3,duration=1,track=50,role='voice'),s.EditClip(id='music',kind='audio',media=audio.name,start=0,duration=2,track=60,role='music')])
  def recognize(options,jid):
   with wave.open(str(s.media(options.video))) as wav:
    rate=wav.getframerate()*wav.getnchannels();samples=array.array('h',wav.readframes(wav.getnframes()))
   def rms(a,z):
    part=samples[int(a*rate):int(z*rate)];return math.sqrt(sum(v*v for v in part)/len(part))/32768
   self.assertLess(rms(.1,.3),.001);self.assertGreater(rms(.7,.9),.02);self.assertLess(rms(1.7,1.9),.001)
   self.assertFalse(options.translate);return {'captions':[{'start':.5,'end':1.5,'text':'Voice'}]}
  with patch.object(s,'recognize',side_effect=recognize):result=s.edit_auto_sub(b,self.jid)
  self.assertEqual(result['captions'][0]['start'],.5)
 def test_folder_validation_and_webm_extension(self):
  from fastapi.testclient import TestClient
  c=TestClient(s.APP)
  self.assertEqual(c.post('/api/output/folder',json={'path':'/folder-that-does-not-exist-revoice'}).status_code,400)
  with tempfile.TemporaryDirectory() as folder:
   result=c.post('/api/output/folder',json={'path':folder}).json();media=self.make('.webm');media.write_bytes(b'demo')
   saved=c.post('/api/output/save',json={'media':media.name,'folder':result['token'],'name':'Test'});self.assertEqual(saved.status_code,200);self.assertTrue(saved.json()['path'].endswith('.webm'))
if __name__=='__main__':unittest.main(verbosity=2)
