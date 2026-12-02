import unittest,sys,types,uuid,tempfile,json
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import server as s
from dialogue import recover_speakers,align_speaker_ids
class DubbingSyncTests(unittest.TestCase):
 def setUp(self):self.jid=uuid.uuid4().hex;s.JOBS[self.jid]={'status':'running'}
 def test_24_characters_are_accepted_and_track_ids_export(self):
  b=s.DialogueTTS(captions=[s.Caption(start=i,end=i+.5,text='a',speaker=str(i)) for i in range(24)],speakers=[s.DialogueVoice(id=str(i),voice='voice'+str(i)) for i in range(24)])
  self.assertEqual(len(b.speakers),24)
  self.assertEqual(s.EditClip(id='v',kind='audio',media='a.wav',start=0,duration=1,track=123).track,123)
 def test_translated_audio_keeps_sentence_slots_gaps_and_character(self):
  original=s.newpath('.wav');s.run(['-f','lavfi','-i','sine=frequency=400:sample_rate=48000','-t','1.2',original]);created=[original];spoken=[]
  caps=[s.Caption(start=1,end=1.4,text='Hello',original='Hello',speaker='A',source_language='en'),s.Caption(start=2.3,end=3,text='Goodbye',original='Goodbye',speaker='B',source_language='en')]
  def fake(b,jid):
   spoken.append((b.text,b.voice));out=s.newpath('.wav');out.write_bytes(original.read_bytes());created.append(out);return {'id':out.name}
  translated=[{**c.model_dump(),'text':text,'translated_text':text,'target_language':'vi'} for c,text in zip(caps,['Xin chào','Tạm biệt'])]
  b=s.DialogueTTS(captions=caps,speakers=[s.DialogueVoice(id='A',voice='Male'),s.DialogueVoice(id='B',voice='Female')],translate=True,target='vi',translator={'engine':'local'})
  try:
   with patch.object(s,'translate_captions',return_value=translated),patch.object(s,'synthesize',side_effect=fake):out=s.synthesize_dialogue(b,self.jid)
   self.assertEqual(spoken,[('Xin chào','Male'),('Tạm biệt','Female')]);self.assertEqual([c['start'] for c in out['clips']],[1,2.3]);self.assertEqual([c['speaker'] for c in out['clips']],['A','B'])
   for part in out['clips']:
    p=s.media(part['id']);created.append(p);self.assertAlmostEqual(s.metadata(p)['duration'],part['duration'],delta=.003)
   mixed=s.newpath('.wav');created.append(mixed)
   s.edit_audio(s.EditRequest(clips=[s.EditClip(id=str(i),kind='audio',media=p['id'],start=p['start'],duration=p['duration'],track=100+i,role='dialogue') for i,p in enumerate(out['clips'])]),mixed,self.jid)
   import soundfile as sf,numpy as np
   audio,rate=sf.read(mixed)
   self.assertLess(float(np.max(np.abs(audio[:int(.9*rate)]))),.001)
   self.assertGreater(float(np.max(np.abs(audio[int(1.02*rate):int(1.3*rate)]))),.02)
   self.assertLess(float(np.max(np.abs(audio[int(1.45*rate):int(2.2*rate)]))),.001)
   self.assertEqual([c['original'] for c in out['captions']],['Hello','Goodbye']);self.assertEqual([c['end'] for c in out['captions']],[1.4,3])
  finally:
   for p in created:p.unlink(missing_ok=True)
 def test_translation_failure_does_not_create_partial_voice(self):
  b=s.DialogueTTS(captions=[s.Caption(start=0,end=1,text='Hello',speaker='A')],speakers=[s.DialogueVoice(id='A')],translate=True,target='vi')
  with patch.object(s,'translate_captions',side_effect=RuntimeError('translation failed')),patch.object(s,'synthesize') as synth:
   with self.assertRaisesRegex(RuntimeError,'translation failed'):s.synthesize_dialogue(b,self.jid)
   synth.assert_not_called()
 def test_retry_preserves_bilingual_content_times_and_stable_character_ids(self):
  caps=[dict(start=1,end=2,text='Xin chào',original='Hello',speaker='MANUAL_A',target_language='vi',source_language='en'),dict(start=3,end=4,text='Tạm biệt',original='Bye',speaker='')]
  turns,mapping=align_speaker_ids(caps,[dict(start=1,end=2,speaker='NEW_2'),dict(start=3.1,end=4,speaker='NEW_1')])
  r,_=recover_speakers(caps,turns)
  self.assertEqual(r[0]['speaker'],'MANUAL_A');self.assertTrue(r[1]['speaker']);self.assertNotEqual(r[0]['speaker'],r[1]['speaker'])
  for old,new in zip(caps,r):
   for k in ['start','end','text','original']:self.assertEqual(old[k],new[k])
 def test_retry_does_not_invent_a_character_across_long_silence(self):
  r,_=recover_speakers([dict(start=10,end=11,text='Unknown')],[dict(start=0,end=1,speaker='A')]);self.assertEqual(r[0]['speaker'],'UNASSIGNED')
 def test_shared_voice_is_allowed_without_collapsing_character_ids_or_time(self):
  caps=[s.Caption(start=i*2,end=i*2+.5,text='Hi',speaker=name) for i,name in enumerate(['A','B','A'])]
  b=s.DialogueTTS(captions=caps,speakers=[s.DialogueVoice(id=name,voice='same') for name in ['A','B']])
  created=[];calls=[]
  def fake(request,jid):
   calls.append(request.voice);out=s.newpath('.wav');created.append(out);s.run(['-f','lavfi','-i','sine=frequency=400:sample_rate=48000','-t','0.2',out]);return {'id':out.name}
  try:
   with patch.object(s,'synthesize',side_effect=fake):result=s.synthesize_dialogue(b,self.jid)
   self.assertEqual(calls,['same']*3);self.assertEqual([c['speaker'] for c in result['clips']],['A','B','A'])
   self.assertEqual([c['start'] for c in result['clips']],[0,2,4])
   created.extend(s.media(c['id']) for c in result['clips'])
  finally:
   for p in created:p.unlink(missing_ok=True)
 def test_windows_unicode_model_loader_uses_bytes_not_native_paths(self):
  import local_translation as m
  with tempfile.TemporaryDirectory(prefix='Quân-') as folder:
   p=Path(folder);(p/'model').mkdir();(p/'model/model.bin').write_bytes(b'weights');(p/'sentencepiece.model').write_bytes(b'tokenizer');(p/'metadata.json').write_text('{}')
   received={}
   def sp(**kw):received['tokenizer']=kw;return object()
   def ct(path,**kw):received['engine']=kw;return object()
   with patch.object(m,'ensure_translation',return_value=p),patch.object(m,'os',types.SimpleNamespace(name='nt')),patch.dict(sys.modules,{'ctranslate2':types.SimpleNamespace(Translator=ct,get_supported_compute_types=lambda dev:{'int8'}),'sentencepiece':types.SimpleNamespace(SentencePieceProcessor=sp)}):m.TranslationModel('en','vi')
   self.assertEqual(received['tokenizer']['model_proto'],b'tokenizer');self.assertEqual(received['engine']['files']['model.bin'],b'weights')
 def test_google_json_transport_has_timeout_and_joins_segments(self):
  import google_translation as g,io
  body=json.dumps([[['Xin chào','Hello'],[' bạn','there']]]).encode()
  with patch.object(g,'urlopen',return_value=io.BytesIO(body)) as send:
   self.assertEqual(g.translate('Hello there','en','vi'),'Xin chào bạn')
  self.assertEqual(send.call_args.kwargs['timeout'],20)
 def test_google_html_fallback_has_timeout(self):
  import google_translation as g,io
  with patch.object(g,'urlopen',side_effect=[RuntimeError('JSON blocked'),io.BytesIO(b'<div class="result-container">Bonjour</div>')]) as send:
   self.assertEqual(g.translate('Hello','en','fr'),'Bonjour')
  self.assertTrue(all(c.kwargs['timeout']==20 for c in send.call_args_list))
if __name__=='__main__':unittest.main()
