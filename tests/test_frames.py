import importlib.util,sys,unittest,shutil,uuid
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('server',ROOT/'engine/server.py');s=importlib.util.module_from_spec(spec);sys.modules['server']=s;spec.loader.exec_module(s)
class FrameTests(unittest.TestCase):
 def test_dimensions(self):
  info={'width':1280,'height':720}
  for mode,size in [('4/5',(1080,1350)),('4/3',(1440,1080)),('21/9',(2520,1080)),('9/16',(1080,1920))]:
   self.assertEqual(s.render_dimensions(s.Render(video='x',ratio=mode),info),size)
  self.assertEqual(s.render_dimensions(s.Render(video='x',ratio='custom',ratio_width=3,ratio_height=2),info),(1920,1280))
  with self.assertRaises(ValueError):s.render_dimensions(s.Render(video='x',ratio='custom',ratio_width=1,ratio_height=100),info)
 def test_render_crop_and_background(self):
  source=s.newpath('.mp4');shutil.copy(ROOT/'dist/demo.mp4',source);jid='frame-test';s.JOBS[jid]={'status':'running'};files=[]
  try:
   for fit in ['contain','cover']:
    b=s.Render(video=source.name,ratio='4/5',frame_fit=fit,frame_color='#ff22aa',scenes=[s.Scene(start=0,end=.4)])
    result=s.render_video(b,jid);out=s.media(result['id']);files.append(out);meta=s.metadata(out)
    self.assertEqual((meta['width'],meta['height']),(1080,1350))
    frame=s.newpath('.png');files.append(frame);s.run(['-ss','0.1','-i',out,'-frames:v','1',frame]);im=Image.open(frame).convert('RGB');r,g,blue=im.getpixel((10,10))
    if fit=='contain':self.assertTrue(r>220 and g<70 and blue>130,(r,g,blue))
    else:self.assertFalse(r>220 and g<70 and blue>130)
   custom=s.Render(video=source.name,ratio='custom',ratio_width=3,ratio_height=2,scenes=[s.Scene(start=0,end=.2)])
   out=s.media(s.render_video(custom,jid)['id']);files.append(out);self.assertEqual((s.metadata(out)['width'],s.metadata(out)['height']),(1920,1280))
  finally:
   source.unlink(missing_ok=True)
   for p in files:p.unlink(missing_ok=True)
if __name__=='__main__':unittest.main(verbosity=2)
