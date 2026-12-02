import unittest,sys,uuid,json,types
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import model_assets as a,server as s
from local_translation import MultilingualTranslator
class MultilingualTests(unittest.TestCase):
 def setUp(self):
  self.jid=uuid.uuid4().hex;s.JOBS[self.jid]={'status':'running'}
  self.cap={'start':1,'end':2,'text':'你好','original':'你好','source_language':'zh','speaker':'B'}
 def test_all_ui_languages_have_bidirectional_local_routes(self):
  from test_ui_options import Options
  p=Options();p.feed((Path(__file__).resolve().parents[1]/'dist/index.html').read_text())
  for source in p.options['sourceLang']:
   if source=='auto':continue
   for target in p.options['targetLang']:
    route=a.translation_route(source,target)
    if route:self.assertEqual(route[0]['from_code'],a.normalize_language(source));self.assertEqual(route[-1]['to_code'],a.normalize_language(target))
  self.assertGreaterEqual(len(p.options['targetLang']),20)
  self.assertEqual(set(p.options['targetLang']),set(p.options['rewriteLanguage']))
 def test_chinese_to_vietnamese_uses_english_pivot(self):
  self.assertEqual([(p['from_code'],p['to_code']) for p in a.translation_route('zh-CN','vi')],[('zh','en'),('en','vi')])
  calls=[]
  def create(source,target,report):
   return types.SimpleNamespace(translate=lambda text:calls.append((source,target,text)) or {'en':'Hello','vi':'Xin chào'}[target])
  with patch('local_translation.TranslationModel',side_effect=create):
   self.assertEqual(MultilingualTranslator('zh','vi',lambda x:None).translate('你好'),'Xin chào')
  self.assertEqual(calls,[('zh','en','你好'),('en','vi','Hello')])
 def test_auto_uses_detected_chinese_and_preserves_timing_speaker(self):
  fake=types.SimpleNamespace(translate=lambda text:'Xin chào')
  with patch.object(s,'LOCAL_TRANSLATORS',{('zh','vi'):fake}):
   result=s.translate_captions([self.cap],'vi',{'engine':'auto','source':'auto'},self.jid)[0]
  for key in ['start','end','speaker','original']:self.assertEqual(result[key],self.cap[key])
  self.assertEqual(result['text'],'Xin chào');self.assertEqual(result['target_language'],'vi')
 def test_vietnamese_to_japanese_is_not_short_circuited(self):
  fake=types.SimpleNamespace(translate=lambda text:'こんにちは')
  with patch.object(s,'LOCAL_TRANSLATORS',{('vi','ja'):fake}):
   r=s.translate_captions([{**self.cap,'source_language':'vi','original':'Xin chào'}],'ja',{'engine':'local'},self.jid)
  self.assertEqual(r[0]['translated_text'],'こんにちは')
 def test_local_unknown_source_reports_actionable_error(self):
  with self.assertRaisesRegex(ValueError,'Ngôn ngữ gốc'):s.translate_captions([{**self.cap,'source_language':None}],'vi',{'engine':'local'},self.jid)
 def test_google_normalizes_chinese_language_code(self):
  calls=[]
  def create(text,source,target):calls.append({'source':source,'target':target});return 'Bonjour'
  with patch.dict(sys.modules,{'google_translation':types.SimpleNamespace(translate=create)}):
   r=s.translate_captions([self.cap],'fr',{'engine':'google'},self.jid)
  self.assertEqual(calls,[{'source':'zh-CN','target':'fr'}]);self.assertEqual(r[0]['text'],'Bonjour')
 def test_auto_local_failure_uses_google_without_losing_original(self):
  with patch('local_translation.MultilingualTranslator',side_effect=RuntimeError('download failed')),patch.object(s,'LOCAL_TRANSLATORS',{}),patch.dict(sys.modules,{'google_translation':types.SimpleNamespace(translate=lambda *args:'Bonjour')}):
   r=s.translate_captions([self.cap],'fr',{'engine':'auto'},self.jid)
  self.assertEqual(r[0]['original'],'你好');self.assertEqual(r[0]['text'],'Bonjour')
 def test_empty_google_is_an_error_not_fake_translation(self):
  with patch.dict(sys.modules,{'google_translation':types.SimpleNamespace(translate=lambda *args:None)}):
   with self.assertRaisesRegex(RuntimeError,'Chưa dịch được'):s.translate_captions([{**self.cap,'source_language':None}],'fr',{'engine':'auto'},self.jid)
 def test_api_targets_selected_language(self):
  with patch.object(s,'rewrite_completion',return_value=json.dumps({'segments':[{'id':0,'text':'Hola'}]})) as complete:
   r=s.translate_captions([self.cap],'es',{'engine':'ai','provider':'openai','model':'test','key':'fake'},self.jid)
  self.assertIn('Tiếng Tây Ban Nha',complete.call_args.args[1][1]['content']);self.assertEqual(r[0]['text'],'Hola')
 def test_same_language_alias_does_not_translate(self):
  r=s.translate_captions([self.cap],'zh-CN',{'engine':'local'},self.jid)
  self.assertEqual(r[0]['text'],'你好')
if __name__=='__main__':unittest.main()
