import importlib.util,sys,unittest,shutil,uuid,subprocess
from pathlib import Path
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('server',ROOT/'engine/server.py');s=importlib.util.module_from_spec(spec);sys.modules['server']=s;spec.loader.exec_module(s)
class PipelineTests(unittest.TestCase):
 def test_remap(self):
  cs=[s.Caption(start=1,end=5,text='crossing')]
  scenes=[s.Scene(id=2,start=3,end=6),s.Scene(id=1,start=0,end=3)]
  result=s.remap(cs,scenes)
  self.assertEqual([(c.start,c.end,c.text) for c in result],[(0,2,'crossing'),(4,6,'crossing')])
 def test_api(self):
  c=TestClient(s.APP)
  self.assertEqual(c.get('/api/health').status_code,200)
  self.assertEqual(c.get('/api/health',headers={'host':'attacker.invalid'}).status_code,403)
  self.assertEqual(c.post('/api/upload?kind=font',files={'file':('evil.exe',b'bad')}).status_code,400)
  self.assertEqual(c.get('/api/files/invalid').status_code,400)
  self.assertEqual(c.get('/api/jobs/invalid').status_code,404)
  self.assertEqual(c.post('/api/scenes',json={'video':'x'},headers={'origin':'https://evil.invalid'}).status_code,403)
  self.assertIn('Quân Auto Lồng Tiếng',c.get('/').text)
 def test_render_and_scene_detection(self):
  sample=s.newpath('.mp4');shutil.copy(ROOT/'dist/demo.mp4',sample)
  audio=s.newpath('.wav');s.run(['-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-t','12',audio])
  jid='test-'+uuid.uuid4().hex;s.JOBS[jid]={'status':'running'}
  outputs=[]
  try:
   scenes=s.detect_scenes(s.VideoRequest(video=sample.name),jid)['scenes']
   self.assertGreaterEqual(len(scenes),3)
   # Every effect is rendered, with original-size output to keep test time modest.
   for effect in ['classic','karaoke','pop','box','typewriter','cinema']:
    b=s.Render(video=sample.name,audio=audio.name,scenes=[s.Scene(id=2,start=3,end=3.5),s.Scene(id=1,start=0,end=.5)],captions=[s.Caption(start=0,end=.5,text='Xin chào'),s.Caption(start=3,end=3.5,text='Hello world')],style=s.SubtitleStyle(effect=effect),ratio='original')
    result=s.render_video(b,jid);out=s.media(result['id']);outputs.append(out);meta=s.metadata(out)
    self.assertAlmostEqual(meta['duration'],1,delta=.15);self.assertTrue(meta['audio']);self.assertEqual(meta['width'],1280)
    frame=s.newpath('.png');outputs.append(frame);s.run(['-ss','0.2','-i',out,'-frames:v','1',frame])
    from PIL import Image
    im=Image.open(frame).convert('RGB');region=im.crop((0,int(im.height*.74),im.width,int(im.height*.9)))
    self.assertGreater(sum(1 for r,g,blue in region.getdata() if r>190 and g>190 and blue>60),15)
   fontpath=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
   if fontpath.exists():
    font=s.newpath('.ttf');shutil.copy(fontpath,font);outputs.append(font)
    b.font=font.name;result=s.render_video(b,jid);outputs.append(s.media(result['id']))
  finally:
   sample.unlink(missing_ok=True);audio.unlink(missing_ok=True)
   for p in outputs:p.unlink(missing_ok=True)
 def test_atempo(self):
  self.assertEqual(s.atempo(4),['atempo=2','atempo=2.000000'])
  self.assertEqual(s.atempo(.25),['atempo=0.5','atempo=0.500000'])
if __name__=='__main__':unittest.main(verbosity=2)
