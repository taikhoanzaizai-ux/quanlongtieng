import sys,unittest,uuid,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import server as s
from dialogue import assign_speakers
class DialogueTests(unittest.TestCase):
 def test_two_similar_voices_keep_distinct_ids_and_split_words(self):
  caps=[dict(start=0,end=2,text='Hello there',words=[dict(start=0,end=.8,word=' Hello'),dict(start=1,end=2,word=' there')])]
  result,amb=assign_speakers(caps,[dict(start=0,end=1,speaker='A'),dict(start=1,end=2,speaker='B')])
  self.assertEqual([c['speaker'] for c in result],['A','B']);self.assertEqual([c['text'] for c in result],['Hello','there']);self.assertEqual(amb,0)
 def test_uncertain_caption_and_silence(self):
  result,amb=assign_speakers([dict(start=0,end=2,text='A B'),dict(start=4,end=5,text='Unknown')],[dict(start=0,end=1,speaker='A'),dict(start=1,end=2,speaker='B')])
  self.assertEqual(amb,1);self.assertEqual(result[-1]['speaker'],'UNASSIGNED')
 def test_tts_routes_each_speaker_and_fits_audio_slots(self):
  jid=uuid.uuid4().hex;s.JOBS[jid]={'status':'running'};created=[];calls=[]
  def fake(b,jid):
   calls.append((b.voice,b.reference));out=s.newpath('.wav');created.append(out);s.run(['-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-t','0.4',out]);return {'id':out.name}
  reference=s.newpath('.wav');reference.write_bytes(b'reference');created.append(reference)
  try:
   b=s.DialogueTTS(captions=[s.Caption(start=0,end=.6,text='one',speaker='A'),s.Caption(start=1,end=1.3,text='two',speaker='B')],speakers=[s.DialogueVoice(id='A',voice='voice-a'),s.DialogueVoice(id='B',voice='voice-b',reference=reference.name)])
   with patch.object(s,'synthesize',side_effect=fake):result=s.synthesize_dialogue(b,jid)
   self.assertEqual(calls,[('voice-a',None),('voice-b',reference.name)]);self.assertEqual([c['start'] for c in result['clips']],[0,1])
   for part in result['clips']:
    out=s.media(part['id']);created.append(out);self.assertAlmostEqual(s.metadata(out)['duration'],part['duration'],delta=.03)
  finally:
   for out in created:out.unlink(missing_ok=True)
 def test_preflight_rejects_invalid_later_caption_before_any_tts(self):
  b=s.DialogueTTS(captions=[s.Caption(start=0,end=1,text='Good',speaker='A'),s.Caption(start=2,end=1,text='Bad',speaker='A')],speakers=[s.DialogueVoice(id='A')])
  with patch.object(s,'synthesize') as synth:
   with self.assertRaisesRegex(ValueError,'0.05'):s.synthesize_dialogue(b,'unused')
   synth.assert_not_called()
 def test_failure_cleans_partial_dialogue_files(self):
  jid=uuid.uuid4().hex;s.JOBS[jid]={'status':'running'};created=[]
  def fake(b,jid):
   if b.text=='fail':raise RuntimeError('model failure')
   out=s.newpath('.wav');created.append(out);s.run(['-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-t','0.1',out]);return {'id':out.name}
  original=s.newpath
  def track(ext):
   out=original(ext);created.append(out);return out
  b=s.DialogueTTS(captions=[s.Caption(start=0,end=1,text='good',speaker='A'),s.Caption(start=1,end=2,text='fail',speaker='A')],speakers=[s.DialogueVoice(id='A')])
  with patch.object(s,'synthesize',side_effect=fake),patch.object(s,'newpath',side_effect=track):
   with self.assertRaisesRegex(RuntimeError,'model failure'):s.synthesize_dialogue(b,jid)
  self.assertTrue(created);self.assertTrue(all(not p.exists() for p in created))
 def test_model_failure_preserves_transcript_and_redacts_token(self):
  import types
  jid=uuid.uuid4().hex;s.JOBS[jid]={'status':'running'}
  raw={'captions':[dict(start=0,end=1,text='Hello')],'warnings':[]}
  # Simulate an installed worker refusing gated model access, with no ML inference.
  with patch.object(Path,'is_file',return_value=True),patch.object(s,'recognize',return_value=raw),patch.object(s,'run'),patch.object(s,'media',return_value=Path('source.wav')),patch.object(s.subprocess,'run',return_value=types.SimpleNamespace(returncode=1,stderr='denied hf_secret123',stdout='')):
   result=s.diarize_dialogue(s.SpeakerAnalyze(video='source.wav',translate=False,hf_token='hf_secret123'),jid)
  self.assertEqual(result['captions'],raw['captions']);self.assertEqual(result['speakers'],[]);self.assertNotIn('hf_secret123',str(result));self.assertIn('giữ lời thoại',result['warnings'][0])
 def test_multi_pass_export_keeps_first_and_last_layers_and_audio(self):
  jid=uuid.uuid4().hex;s.JOBS[jid]={'status':'running'};created=[]
  try:
   src=s.newpath('.mp4');created.append(src);s.run(['-f','lavfi','-i','color=c=red:s=160x90:r=30','-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-t','1','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',src])
   clips=[s.EditClip(id=str(i),kind='video',media=src.name,start=i*.1,duration=.1,track=0,volume=.2) for i in range(17)]
   b=s.EditRequest(ratio='original',style=s.SubtitleStyle(enabled=False),clips=clips,output_folder='invalid-token')
   result=s.render_edit(b,jid);out=s.media(result['id']);created.append(out)
   self.assertTrue(result['warnings']);self.assertIsNone(result['saved_path']);self.assertTrue(s.metadata(out)['audio']);self.assertAlmostEqual(s.metadata(out)['duration'],1.7,delta=.1)
   from PIL import Image
   for time in [.05,.85,1.65]:
    png=s.newpath('.png');created.append(png);s.run(['-ss',time,'-i',out,'-frames:v','1',png]);r,g,b=Image.open(png).convert('RGB').getpixel((80,45));self.assertGreater(r,220);self.assertLess(g,30)
  finally:
   for out in created:out.unlink(missing_ok=True)
if __name__=='__main__':unittest.main()
