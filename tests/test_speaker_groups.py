import unittest,sys,types,uuid,json
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
from speaker_groups import limit_groups,stable_profiles
from voice_gender import voice_windows
import server as s
class SpeakerGroupTests(unittest.TestCase):
 def fixtures(self):
  profiles=[];turns=[]
  for i in range(10):
   gender='male' if i<5 else 'female';vec=np.array([1,(i%5)*.04,.01,0] if i<5 else [0,.01,1,(i%5)*.04],dtype=float);vec/=np.linalg.norm(vec)
   profiles.append(dict(id='RAW_'+str(i),embedding=vec.tolist(),gender=gender,gender_confidence=.98))
   turns.append(dict(start=i*2,end=i*2+1.2,speaker='RAW_'+str(i)))
  return turns,profiles
 def test_ten_source_people_reduce_to_exactly_four_gender_separate_groups(self):
  turns,profiles=self.fixtures();result,groups=limit_groups(turns,profiles,4)
  self.assertEqual(len(groups),4);self.assertEqual(len(set(t['speaker'] for t in result)),4)
  self.assertEqual([(t['start'],t['end']) for t in result],[(t['start'],t['end']) for t in turns])
  source_gender={p['id']:p['gender'] for p in profiles};lookup={p['id']:p['gender'] for p in groups}
  for old,new in zip(turns,result):self.assertEqual(source_gender[old['speaker']],lookup[new['speaker']])
  self.assertEqual(sum(p['source_count'] for p in groups),10)
 def test_same_original_speaker_uses_same_group_in_later_sentences(self):
  turns,profiles=self.fixtures();turns+=[dict(start=21,end=22,speaker='RAW_0'),dict(start=23,end=24,speaker='RAW_7')]
  result,_=limit_groups(turns,profiles,4);self.assertEqual(result[0]['speaker'],result[-2]['speaker']);self.assertEqual(result[7]['speaker'],result[-1]['speaker'])
 def test_more_requested_than_speech_does_not_invent_people(self):
  turns,profiles=self.fixtures();r,p=limit_groups(turns[:2],profiles[:2],4);self.assertEqual(len(p),2)
 def test_one_group_cannot_force_male_and_female_into_one_voice(self):
  turns,profiles=self.fixtures()
  with self.assertRaisesRegex(ValueError,'ít nhất 2'):limit_groups(turns,profiles,1)
 def test_acoustic_matching_preserves_old_names_after_cluster_ids_and_order_change(self):
  old=[dict(id='PersonOne',gender='male',embedding=[1,0,0]),dict(id='PersonTwo',gender='female',embedding=[0,1,0])]
  new=[dict(id='New0',gender='female',embedding=[0,.99,.01]),dict(id='New1',gender='male',embedding=[.99,0,.01])]
  turns=[dict(start=0,end=1,speaker='New0'),dict(start=3,end=4,speaker='New1')]
  r,p=stable_profiles(turns,new,old);self.assertEqual([t['speaker'] for t in r],['PersonTwo','PersonOne']);self.assertEqual(len({p['id'] for p in p}),2)
 def test_opposite_category_vetoes_even_identical_embedding(self):
  r,p=stable_profiles([dict(start=0,end=1,speaker='N')],[dict(id='N',gender='female',embedding=[1,0])],[dict(id='OldMale',gender='male',embedding=[1,0])]);self.assertNotEqual(p[0]['id'],'OldMale')
 def test_short_replies_same_acoustic_speaker_supply_category_evidence(self):
  samples=np.ones(16000*8,dtype=np.float32);turns=[dict(start=i,end=i+.6,speaker='A') for i in range(3)]
  windows=voice_windows(samples,16000,turns,'A');self.assertEqual(len(windows),1);self.assertGreaterEqual(len(windows[0]),24000)
 def test_worker_uses_auto_identities_before_gender_aware_cap(self):
  import speaker_worker as w
  turns,profiles=self.fixtures();genders={p['id']:p['gender'] for p in profiles}
  pipeline=types.SimpleNamespace(process=lambda x:types.SimpleNamespace(sort_by_start_time=lambda:[types.SimpleNamespace(start=t['start'],end=t['end'],speaker=i) for i,t in enumerate(turns)]))
  fake=types.SimpleNamespace(classify=lambda windows:{'gender':genders[windows[0]],'confidence':.99})
  with patch.object(w,'make_diarizer',return_value=pipeline) as make,patch.object(w,'embeddings',return_value={p['id']:p['embedding'] for p in profiles}),patch('voice_gender.VoiceGenderClassifier',return_value=fake),patch('voice_gender.voice_windows',side_effect=lambda samples,rate,turns,name:[name]):
   r=w.analyze(np.ones(32000,dtype=np.float32),4,True)
  make.assert_called_once_with(0);self.assertEqual(len(r['profiles']),2);self.assertEqual(r['detected_count'],2);self.assertEqual(r['raw_cluster_count'],10);self.assertEqual(r['requested_count'],4)
 def test_server_blocks_known_wrong_preset_before_tts(self):
  request=s.DialogueTTS(captions=[s.Caption(start=0,end=1,text='Hi',speaker='A')],speakers=[s.DialogueVoice(id='A',gender='male',voice='Mai Anh')])
  with patch.object(s,'synthesize') as synth:
   with self.assertRaisesRegex(ValueError,'trái nhóm'):s.synthesize_dialogue(request,'unused')
   synth.assert_not_called()
 def test_loaded_voice_api_uses_canonical_ids_and_category_metadata(self):
  fake=types.SimpleNamespace(_preset_voices={'Hải Đăng':{'gender':'male'}},list_preset_voices=lambda:[('⭐ Hải Đăng','Hải Đăng')])
  with patch.object(s,'TTS',fake):r=s.voices()['voices'][0]
  self.assertEqual(r['id'],'Hải Đăng');self.assertEqual(r['gender'],'male')
if __name__=='__main__':unittest.main()
