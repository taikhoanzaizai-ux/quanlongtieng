"""A-B-A conversations must retain acoustic identity, without turn-count heuristics."""
import sys,unittest,math,types
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
from speaker_groups import consolidate_identities,limit_groups,stable_profiles
from dialogue import recover_speakers
import speaker_worker as worker

def profile(name,feature,gender='male'):
 return dict(id=name,embedding=feature,gender=gender,gender_confidence=.95)

class SpeakerIdentityTests(unittest.TestCase):
 def fixture(self):
  # Each new RAW label is a different fragment, not a new real person.
  turns=[dict(start=i*2,end=i*2+1,speaker='RAW_'+str(i)) for i in range(6)]
  features=[[1,.02,0],[0,1,.01],[1,-.01,0],[.02,1,.01],[1,.04,.01],[.01,1,-.02]]
  return turns,[profile(t['speaker'],v) for t,v in zip(turns,features)]
 def test_aba_repeated_turns_consolidate_even_without_a_count(self):
  turns,profiles=self.fixture();out,people=consolidate_identities(turns,profiles)
  self.assertEqual(len(people),2)
  self.assertEqual([t['speaker'] for t in out],['RAW_0','RAW_1']*3)
  self.assertEqual([(t['start'],t['end']) for t in out],[(t['start'],t['end']) for t in turns])
  capped,groups=limit_groups(out,people,4)
  self.assertEqual(len(groups),2) # chosen count is no reason to invent people
  self.assertEqual(sum(p['source_count'] for p in groups),6)
  caps=[dict(start=t['start'],end=t['end'],text='Bản dịch',original='Source',target_language='vi') for t in turns]
  assigned,_=recover_speakers(caps,capped)
  self.assertEqual([c['speaker'] for c in assigned],['SPEAKER_0','SPEAKER_1']*3)
  for before,after in zip(caps,assigned):
   for key in before:self.assertEqual(before[key],after[key])
 def test_same_gender_and_same_text_are_not_enough_to_merge(self):
  turns,profiles=self.fixture();out,people=consolidate_identities(turns,profiles)
  self.assertNotEqual(out[0]['speaker'],out[1]['speaker'])
 def test_missing_invalid_features_are_not_a_new_person_per_sentence_heuristic(self):
  turns,profiles=self.fixture();profiles=[{**p,'embedding':[]} for p in profiles]
  out,people=consolidate_identities(turns,profiles)
  self.assertEqual(out,turns);self.assertEqual(len(people),6)
 def test_simultaneous_and_opposite_category_stay_separate(self):
  turns=[dict(start=0,end=2,speaker='A'),dict(start=1,end=3,speaker='B')]
  for profiles in [[profile('A',[1,0]),profile('B',[1,0])],[profile('A',[1,0]),profile('B',[1,0],'female')]]:
   self.assertEqual(len(consolidate_identities(turns,profiles)[1]),2)
  turns[1]['start']=3;turns[1]['end']=4
  self.assertEqual(len(consolidate_identities(turns,[profile('A',[1,0]),profile('B',[1,0],'female')])[1]),2)
 def test_complete_link_prevents_similarity_chain_collapsing_different_people(self):
  turns=[dict(start=i*2,end=i*2+1,speaker=str(i)) for i in range(3)]
  people=[profile(str(i),[math.cos(a),math.sin(a)]) for i,a in enumerate([0,.6,1.2])]
  out,people=consolidate_identities(turns,people)
  self.assertEqual(len(people),2);self.assertNotEqual(out[0]['speaker'],out[2]['speaker'])
 def test_retry_keeps_person_identity_after_fragments_merge(self):
  turns,profiles=self.fixture();out,people=consolidate_identities(turns,profiles);out,people=limit_groups(out,people,0)
  old=[profile('Known_A',[1,0,0]),profile('Known_B',[0,1,0])]
  out,people=stable_profiles(out,people,old)
  self.assertEqual([t['speaker'] for t in out],['Known_A','Known_B']*3)
 def test_worker_runs_identity_pass_before_count_limit(self):
  turns,profiles=self.fixture()
  pipeline=types.SimpleNamespace(process=lambda samples:types.SimpleNamespace(sort_by_start_time=lambda:[types.SimpleNamespace(start=t['start'],end=t['end'],speaker=i) for i,t in enumerate(turns)]))
  with patch.object(worker,'make_diarizer',return_value=pipeline),patch.object(worker,'embeddings',return_value={p['id']:p['embedding'] for p in profiles}):
   for count in [0,4]:
    result=worker.analyze(np.ones(16000),count,False)
    self.assertEqual(result['detected_count'],2);self.assertEqual(result['raw_cluster_count'],6)
    self.assertEqual(len(result['profiles']),2)
    self.assertEqual([t['speaker'] for t in result['turns']],['SPEAKER_0','SPEAKER_1']*3)

if __name__=='__main__':unittest.main()
