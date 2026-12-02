import sys,unittest,types,tempfile,json,os,uuid
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import numpy as np
from voice_gender import summarize,voice_windows,VoiceGenderClassifier
import server as s
class VoiceCategoryTests(unittest.TestCase):
 def test_strong_consistent_scores_and_label_order(self):
  self.assertEqual(summarize([[.99,.01],[.91,.09]],['female','male'])['gender'],'female')
  self.assertEqual(summarize([[.99,.01]],['male','female'])['gender'],'male')
 def test_uncertain_disagreement_and_no_speech_remain_unknown(self):
  for scores in [[],[[.6,.4]],[[.99,.01],[.1,.9]]]:self.assertEqual(summarize(scores,['female','male'])['gender'],'unknown')
 def test_windows_only_use_requested_speaker_and_bound_memory(self):
  samples=np.arange(16000*30,dtype=np.float32)
  turns=[dict(start=0,end=1,speaker='A'),dict(start=1,end=10,speaker='B'),dict(start=11,end=20,speaker='A'),dict(start=20,end=25,speaker='A')]
  parts=voice_windows(samples,16000,turns,'A');self.assertEqual(len(parts),2)
  self.assertTrue(all(24000<=len(x)<=64000 for x in parts));self.assertGreaterEqual(min(x.min() for x in parts),11*16000)
 def test_mock_onnx_preprocessing_attention_mask_and_silence(self):
  classifier=object.__new__(VoiceGenderClassifier);classifier.labels=['female','male'];seen=[]
  class Session:
   def get_inputs(self):return [types.SimpleNamespace(name='input_values'),types.SimpleNamespace(name='attention_mask')]
   def run(self,_,inputs):seen.append(inputs);return [np.array([[0,5]],dtype=np.float32)]
  classifier.session=Session()
  self.assertEqual(classifier.classify([np.zeros(32000,dtype=np.float32)])['gender'],'unknown');self.assertEqual(seen,[])
  result=classifier.classify([np.sin(np.arange(32000)*.1).astype(np.float32)])
  self.assertEqual(result['gender'],'male');self.assertEqual(seen[0]['input_values'].shape,(1,32000));self.assertAlmostEqual(float(seen[0]['input_values'].mean()),0,places=5);self.assertEqual(seen[0]['attention_mask'].dtype,np.int64)
 def test_initialize_disables_telemetry_before_session_and_downloads_pinned_data(self):
  calls=[]
  with tempfile.TemporaryDirectory() as folder:
   config=Path(folder)/'config.json';config.write_text(json.dumps({'id2label':{'0':'female','1':'male'}}))
   def download(model,name,**kwargs):self.assertFalse(kwargs['token']);self.assertEqual(len(kwargs['revision']),40);return str(config) if name=='config.json' else 'model.onnx'
   def session(*a,**kw):self.assertEqual(os.environ['ORT_DISABLE_TELEMETRY'],'1');self.assertEqual(calls,['off']);return object()
   ort=types.SimpleNamespace(disable_telemetry_events=lambda:calls.append('off'),SessionOptions=types.SimpleNamespace,InferenceSession=session)
   with patch.dict(sys.modules,{'onnxruntime':ort,'huggingface_hub':types.SimpleNamespace(hf_hub_download=download)}):VoiceGenderClassifier()
 def test_worker_result_reaches_speaker_mapping_without_changing_ids(self):
  jid=uuid.uuid4().hex;s.JOBS[jid]={'status':'running'}
  raw={'captions':[dict(start=0,end=2,text='Hello'),dict(start=2,end=4,text='Hi')],'warnings':[]}
  response={'turns':[dict(start=0,end=2,speaker='S1'),dict(start=2,end=4,speaker='S2')],'genders':{'S1':{'gender':'male','confidence':.97},'S2':{'gender':'female','confidence':.96}},'warnings':[]}
  worker=types.SimpleNamespace(returncode=0,stdout='QUAN_SPEAKERS='+json.dumps(response),stderr='')
  with patch.object(Path,'is_file',return_value=True),patch.object(s,'recognize',return_value=raw),patch.object(s,'run'),patch.object(s,'media',return_value=Path('source.wav')),patch.object(s.subprocess,'run',return_value=worker) as process:
   result=s.diarize_dialogue(s.SpeakerAnalyze(video='source.wav',translate=False,auto_gender=True),jid)
  self.assertEqual([p['gender'] for p in result['speakers']],['male','female']);self.assertEqual([c['speaker'] for c in result['captions']],['S1','S2']);self.assertTrue(json.loads(process.call_args.kwargs['input'])['auto_gender'])
if __name__=='__main__':unittest.main()
