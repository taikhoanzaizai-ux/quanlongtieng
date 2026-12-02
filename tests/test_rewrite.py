import importlib.util,json,sys,threading,time,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('server',ROOT/'engine/server.py');s=importlib.util.module_from_spec(spec);sys.modules['server']=s;spec.loader.exec_module(s)
class RewritingTests(unittest.TestCase):
 def setUp(self):self.jid='rewrite-test';s.JOBS[self.jid]={'status':'running'}
 def test_chunks_preserve_full_input(self):
  for text in [('nội dung và số liệu 2026. '*900),'测'*11000]:
   parts=s.rewrite_chunks(text);self.assertEqual(''.join(parts),text);self.assertTrue(all(len(p)<=3500 for p in parts))
 def test_timed_rewrite_preserves_timestamps(self):
  cs=[s.Caption(start=1,end=3,speaker='A',text='Ngày 12 tháng 3 có 20 người.'),s.Caption(start=5,end=8,text='Họ tham gia buổi học đầu tiên.')]
  b=s.RewriteRequest(text='\n'.join(c.text for c in cs),captions=cs,style='news')
  returned={'segments':[{'id':0,'text':'Có 20 người tham gia vào ngày 12 tháng 3.'},{'id':1,'text':'Đó là buổi học đầu tiên của họ.'}]}
  with patch.object(s,'rewrite_completion',return_value=json.dumps(returned)):
   r=s.rewrite_script(b,self.jid)
  self.assertEqual([(c['start'],c['end']) for c in r['captions']],[(1,3),(5,8)])
  self.assertIn('20',r['text'])
  self.assertEqual(r['captions'][0]['speaker'],'A')
 def test_bad_segment_structure_is_rejected(self):
  cs=[s.Caption(start=0,end=2,text='Một câu nội dung đủ dài để viết lại.')]
  b=s.RewriteRequest(text=cs[0].text,captions=cs)
  with patch.object(s,'rewrite_completion',return_value='{"segments":[{"id":9,"text":"Sai id"}]}'):
   with self.assertRaisesRegex(RuntimeError,'cấu trúc'):s.rewrite_script(b,self.jid)
  self.assertEqual(cs[0].text,'Một câu nội dung đủ dài để viết lại.')
 def test_stale_caption_source_is_rejected(self):
  b=s.RewriteRequest(text='Nguồn văn bản này đã được sửa khác.',captions=[s.Caption(start=0,end=2,text='Nguồn cũ')])
  with self.assertRaisesRegex(ValueError,'nguồn đã đổi'):s.rewrite_script(b,self.jid)
 def test_real_http_transport_and_job(self):
  observed=[]
  class Handler(BaseHTTPRequestHandler):
   def do_POST(self):
    payload=json.loads(self.rfile.read(int(self.headers['Content-Length'])));observed.append((self.path,payload,self.headers.get('Authorization')))
    result={'choices':[{'finish_reason':'stop','message':{'content':'Một cách kể mới, giữ đầy đủ ý chính và số liệu.'}}]}
    raw=json.dumps(result).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(raw)
   def log_message(self,*args):pass
  server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
  try:
   client=TestClient(s.APP);r=client.post('/api/rewrite',json={'text':'Đây là kịch bản gốc cần được viết lại.','endpoint':f'http://127.0.0.1:{server.server_port}/v1','api_key':'test-key','model':'test-model'})
   self.assertEqual(r.status_code,200);jid=r.json()['id']
   for _ in range(100):
    status=client.get('/api/jobs/'+jid).json()
    if status['status'] in ('done','error'):break
    time.sleep(.01)
   self.assertEqual(status['status'],'done',status);self.assertIn('cách kể mới',status['result']['text'])
   self.assertEqual(observed[0][0],'/v1/chat/completions');self.assertEqual(observed[0][1]['model'],'test-model');self.assertEqual(observed[0][2],'Bearer test-key');self.assertNotIn('test-key',json.dumps(status))
  finally:server.shutdown();server.server_close()
 def test_insecure_remote_endpoint_rejected(self):
  b=s.RewriteRequest(text='Nội dung kịch bản cần được viết lại.',endpoint='http://example.com/v1')
  with self.assertRaisesRegex(ValueError,'HTTPS'):s.rewrite_completion(b,[])
if __name__=='__main__':unittest.main(verbosity=2)
