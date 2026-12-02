import importlib.util,json,os,sys,unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('server',ROOT/'engine/server.py');s=importlib.util.module_from_spec(spec);sys.modules['server']=s;spec.loader.exec_module(s)
class ProviderTests(unittest.TestCase):
 def test_openai_uses_responses_and_fixed_endpoint(self):
  b=s.RewriteRequest(text='Đây là bản kịch bản cần được viết lại.',provider='openai',model='gpt-6.1-sol',api_key='dummy-key',endpoint='https://attacker.invalid')
  result={'status':'completed','output':[{'type':'reasoning','summary':[]},{'type':'message','content':[{'type':'output_text','text':'Bản viết lại.'}]}]}
  with patch.object(s,'provider_json',return_value=result) as call:
   self.assertEqual(s.rewrite_completion(b,[{'role':'system','content':'Edit'},{'role':'user','content':'Source'}]),'Bản viết lại.')
  endpoint,path,key,payload=call.call_args.args
  self.assertEqual(endpoint,'https://api.openai.com/v1');self.assertEqual(path,'/responses');self.assertEqual(key,'dummy-key')
  self.assertFalse(payload['store']);self.assertEqual(payload['input'][0]['role'],'developer');self.assertNotIn('max_tokens',payload);self.assertNotIn('temperature',payload)
 def test_gemini_and_deepseek_protocols(self):
  for provider,endpoint in [('gemini','https://generativelanguage.googleapis.com/v1beta/openai'),('deepseek','https://api.deepseek.com')]:
   with self.subTest(provider=provider):
    b=s.RewriteRequest(text='Đây là bản kịch bản cần được viết lại.',provider=provider,model='test-model',api_key='dummy')
    with patch.object(s,'provider_json',return_value={'choices':[{'finish_reason':'stop','message':{'content':'Kết quả'}}]}) as call:
     self.assertEqual(s.rewrite_completion(b,[]),'Kết quả')
    self.assertEqual(call.call_args.args[0],endpoint);self.assertEqual(call.call_args.args[1],'/chat/completions')
 def test_missing_key_is_clear(self):
  with patch.dict(os.environ,{},clear=True):
   client=TestClient(s.APP);r=client.post('/api/rewrite/check',json={'provider':'openai','model':'gpt-6.1-sol'})
   self.assertEqual(r.status_code,400);self.assertIn('API key',r.json()['detail'])
 def test_env_key_is_used_without_returning_it(self):
  with patch.dict(os.environ,{'OPENAI_API_KEY':'server-secret'}):
   b=s.ProviderConnection(provider='openai',model='gpt-6.1-sol')
   self.assertEqual(s.provider_connection(b)[2],'server-secret')
   with patch.object(s,'provider_json',return_value={'status':'completed','output':[{'type':'message','content':[{'type':'output_text','text':'OK'}]}]}):
    client=TestClient(s.APP);r=client.post('/api/rewrite/check',json={'provider':'openai','model':'gpt-6.1-sol'})
    self.assertEqual(r.status_code,200);self.assertTrue(r.json()['model_listed']);self.assertNotIn('server-secret',r.text)
 def test_model_lists_are_filtered_and_normalized(self):
  b=s.ProviderConnection(provider='gemini',api_key='dummy')
  with patch.object(s,'provider_json',return_value={'data':[{'id':'models/gemini-3.8-flash'},{'id':'models/gemini-embedding-001'}]}):
   self.assertEqual(s.list_rewrite_models(b)['models'],['gemini-3.8-flash'])
 def test_connection_calls_model_and_handles_bad_response(self):
  client=TestClient(s.APP)
  with patch.object(s,'provider_json',return_value={'choices':[{'finish_reason':'stop','message':{'content':'OK'}}]}) as call:
   r=client.post('/api/rewrite/check',json={'provider':'openai','model':'test-model','api_key':'dummy','protocol':'chat'})
   self.assertEqual(r.status_code,200)
   self.assertEqual(call.call_args.args[1],'/chat/completions')
   self.assertEqual(call.call_args.args[3]['model'],'test-model')
   self.assertIn('max_completion_tokens',call.call_args.args[3])
  for invalid in [[],{'data':[{'id':'test-model'}]}]:
   with patch.object(s,'provider_json',return_value=invalid):
    r=client.post('/api/rewrite/check',json={'provider':'openai','model':'test-model','api_key':'dummy'})
    self.assertEqual(r.status_code,400)
 def test_responses_incomplete_or_refused_not_applied(self):
  for data in [{'status':'incomplete','output':[]},{'status':'completed','output':[{'type':'message','content':[{'type':'refusal','refusal':'No'}]}]}]:
   with self.assertRaises(RuntimeError):s.parse_rewrite_response(data,'responses')
 def test_custom_responses_and_ollama_remote_rules(self):
  b=s.ProviderConnection(provider='custom',endpoint='http://localhost:11434/v1/responses',protocol='responses')
  self.assertEqual(s.provider_connection(b)[:2],('http://localhost:11434/v1','responses'))
  with self.assertRaises(ValueError):s.provider_connection(s.ProviderConnection(provider='ollama',endpoint='https://other-server.invalid/v1'))
if __name__=='__main__':unittest.main(verbosity=2)
