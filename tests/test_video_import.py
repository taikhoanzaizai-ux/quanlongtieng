import sys,unittest,uuid,types,tempfile,json,hashlib
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import server as s
import download_links as links
class VideoImportTests(unittest.TestCase):
 def setUp(self):
  self.created=[];self.jid=uuid.uuid4().hex;s.JOBS[self.jid]={'status':'running'}
 def path(self,ext):
  p=s.newpath(ext);self.created.append(p);return p
 def tearDown(self):
  for p in self.created:p.unlink(missing_ok=True)
 def test_douyin_modal_and_shared_text_normalize_to_single_video(self):
  video_id='7659291164881691252';canonical='https://www.douyin.com/video/'+video_id
  for url in ('https://www.douyin.com/user/self?from_tab_name=main&modal_id='+video_id+'&showTab=like','https://www.douyin.com/discover?modal_id='+video_id,'https://www.douyin.com/share/video/'+video_id+'/?foo=bar','Chia sẻ 复制链接 '+canonical+' 复制此链接'):
   self.assertEqual(links.normalize_video_url(url),canonical)
  from yt_dlp.extractor.tiktok import DouyinIE
  self.assertTrue(DouyinIE.suitable(canonical))
  for bad in ('https://www.douyin.com/user/self','https://www.douyin.com/user/abc','https://www.douyin.com/note/'+video_id,'https://www.douyin.com/?modal_id=abc'):
   with self.subTest(url=bad),self.assertRaises(ValueError):links.normalize_video_url(bad)
  self.assertEqual(links.normalize_video_url('Xem https://v.douyin.com/abcd/。'), 'https://v.douyin.com/abcd/')
 def test_decoder_conversion_and_thumbnail_for_unsupported_pixel_format(self):
  src=self.path('.mp4');s.run(['-f','lavfi','-i','testsrc=size=160x90:rate=10','-t','0.6','-c:v','libx264','-pix_fmt','yuv444p',src]);before=hashlib.sha256(src.read_bytes()).hexdigest()
  result=s.prepare_video_file(src,self.jid,'Tải xuống (6).mp4');self.created.extend([s.DATA/result['id'],s.DATA/result['thumbnail']]);self.assertTrue(result['reencoded']);self.assertGreater((s.DATA/result['thumbnail']).stat().st_size,100)
  probe=s.run(['-i',s.DATA/result['id']],check=False).stderr;self.assertIn('yuv420p',probe);self.assertIn('Video: h264',probe);self.assertEqual(result['name'],'Tải xuống (6).mp4');self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(),before)
  with patch.object(s,'run',side_effect=AssertionError('cache must not reencode')):self.assertEqual(s.prepare_video_file(src,self.jid)['id'],result['id'])
 def test_hevc_10bit_is_converted_to_browser_h264(self):
  src=self.path('.mp4');s.run(['-f','lavfi','-i','color=c=blue:s=160x96:r=10','-t','0.5','-c:v','libx265','-pix_fmt','yuv420p10le','-x265-params','pools=1:frame-threads=1:log-level=error',src]);ready=s.prepare_video_file(src,self.jid);self.created.extend([s.DATA/ready['id'],s.DATA/ready['thumbnail']]);self.assertTrue(ready['reencoded']);probe=s.run(['-i',s.DATA/ready['id']],check=False).stderr;self.assertIn('Video: h264',probe);self.assertIn('yuv420p',probe);self.assertNotIn('yuv420p10le',probe)
 def test_normalization_reports_progress_and_preserves_duration(self):
  src=self.path('.mp4');s.run(['-f','lavfi','-i','color=c=green:s=160x96:r=10','-t','0.8','-c:v','libx265','-x265-params','pools=1:frame-threads=1:log-level=error',src]);updates=[]
  with patch.object(s,'message',side_effect=lambda jid,text:updates.append(text)):
   ready=s.prepare_video_file(src,self.jid)
  self.created.extend([s.DATA/ready['id'],s.DATA/ready['thumbnail']]);self.assertTrue(any('%' in x for x in updates));self.assertTrue(any('99%' in x for x in updates));self.assertAlmostEqual(ready['duration'],.8,delta=.15)
 def test_compatible_h264_remux_and_forced_repair(self):
  src=self.path('.mp4');s.run(['-f','lavfi','-i','color=c=red:s=160x90:r=10','-t','0.6','-c:v','libx264','-pix_fmt','yuv420p',src]);ready=s.prepare_video_file(src,self.jid);self.created.extend([s.DATA/ready['id'],s.DATA/ready['thumbnail']]);self.assertFalse(ready['reencoded']);forced=s.prepare_video_file(src,self.jid,force=True);self.created.extend([s.DATA/forced['id'],s.DATA/forced['thumbnail']]);self.assertTrue(forced['reencoded']);self.assertNotEqual(ready['id'],forced['id']);self.assertTrue(src.is_file())
 def test_bad_mp4_is_rejected_without_removing_original(self):
  src=self.path('.mp4');src.write_text('<html>Not a video</html>');before=set(s.DATA.glob('*.jpg'))
  with self.assertRaisesRegex(ValueError,'không có luồng hình'):s.prepare_video_file(src,self.jid)
  self.assertTrue(src.is_file());self.assertEqual(set(s.DATA.glob('*.jpg')),before)
 def test_download_uses_normalized_url_and_cleans_cookie_copy(self):
  cookie=self.path('.txt');cookie.write_text('# Netscape HTTP Cookie File\n');token=uuid.uuid4().hex;s.DOWNLOAD_COOKIES[token]=cookie;seen={}
  class Downloader:
   def __init__(self,opts):self.opts=opts;seen['opts']=opts
   def __enter__(self):return self
   def __exit__(self,*args):pass
   def extract_info(self,url,download):seen['url']=url;Path(self.opts['outtmpl'].replace('%(ext)s','mp4')).write_bytes(b'fixture');return {'title':'Test'}
  canonical='https://www.douyin.com/video/7659291164881691252'
  with patch.object(links,'resolve_video_url',return_value=canonical),patch.dict(sys.modules,{'yt_dlp':types.SimpleNamespace(YoutubeDL=Downloader)}),patch.object(s,'prepare_video_file',return_value={'id':'normalized.mp4'}) as prepare:
   result=s.download_video(s.Download(url='profile-modal',cookie_token=token),self.jid)
  self.assertEqual(seen['url'],canonical);self.assertEqual(seen['opts']['cookiefile'],str(cookie));self.assertEqual(result['id'],'normalized.mp4');self.assertFalse(cookie.exists());self.assertNotIn(token,s.DOWNLOAD_COOKIES);self.assertFalse(prepare.call_args.args[0].exists())
 def test_cookie_upload_restricts_scope_and_is_not_exposed_as_media(self):
  from fastapi.testclient import TestClient
  client=TestClient(s.APP);raw='# Netscape HTTP Cookie File\n.douyin.com\tTRUE\t/\tTRUE\t0\tttwid\tdemo\n.example.com\tTRUE\t/\tTRUE\t0\tother\tother\n'
  r=client.post('/api/download/cookies',files={'file':('cookies.txt',raw.encode(),'text/plain')});self.assertEqual(r.status_code,200);token=r.json()['token'];path=s.DOWNLOAD_COOKIES.pop(token)
  try:self.assertIn('douyin.com',path.read_text());self.assertNotIn('example.com',path.read_text());self.assertEqual(client.post('/api/download/cookies',files={'file':('bad.txt',b'bad','text/plain')}).status_code,400)
  finally:path.unlink(missing_ok=True)
if __name__=='__main__':unittest.main()
