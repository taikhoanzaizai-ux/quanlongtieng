import importlib.util,sys,uuid,unittest,math,wave,array
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('clip_server',ROOT/'engine/server.py');s=importlib.util.module_from_spec(spec);sys.modules['clip_server']=s;spec.loader.exec_module(s)
class ClipToolsTests(unittest.TestCase):
 def setUp(self):
  self.files=[];self.jid=uuid.uuid4().hex;s.JOBS[self.jid]={'status':'running'}
  self.source=self.make('.png');im=Image.new('RGB',(160,100));d=ImageDraw.Draw(im);d.rectangle((0,0,79,49),fill='red');d.rectangle((80,0,159,49),fill='lime');d.rectangle((0,50,79,99),fill='blue');d.rectangle((80,50,159,99),fill='yellow');im.save(self.source)
 def make(self,ext):
  p=s.newpath(ext);self.files.append(p);return p
 def tearDown(self):
  for p in self.files:p.unlink(missing_ok=True)
 def apply(self,**kwargs):
  c=s.EditClip(kind='image',media=self.source.name,duration=1,**kwargs);out=self.make('.png');s.run(['-i',self.source,'-vf',s.visual_effects(c),'-frames:v','1',out]);return Image.open(out).convert('RGBA')
 def test_flips_crop_and_quarter_turn(self):
  self.assertEqual(self.apply(flip_h=True).getpixel((10,10))[:3],(0,255,0))
  self.assertEqual(self.apply(flip_v=True).getpixel((10,10))[:3],(0,0,255))
  rotated=self.apply(rotation=90);self.assertEqual(rotated.size,(100,160));self.assertEqual(rotated.getpixel((10,10))[:3],(0,0,255))
  cropped=self.apply(crop_left=50,rotation=90);self.assertEqual(cropped.size,(100,80));self.assertEqual(cropped.getpixel((10,10))[:3],(255,255,0))
 def test_free_rotation_transparency_and_grading(self):
  im=self.apply(rotation=30);self.assertEqual(im.size,(189,167));self.assertEqual(im.getpixel((0,0))[3],0)
  im=self.apply(brightness=1.12,contrast=.9,saturation=0);r,g,b,a=im.getpixel((10,10));self.assertLessEqual(max(r,g,b)-min(r,g,b),2);self.assertEqual(a,255)
 def test_invalid_crop_rejected(self):
  b=s.EditRequest(clips=[s.EditClip(kind='image',media=self.source.name,duration=1,crop_left=70,crop_right=30)])
  with self.assertRaisesRegex(ValueError,'Crop'):s.validate_edit(b)
 def test_mp4_fades_picture_and_audio(self):
  video=self.make('.mp4');s.run(['-loop','1','-i',self.source,'-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-t','1.2','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',video])
  c=s.EditClip(kind='video',media=video.name,duration=1.2,flip_h=True,rotation=90,crop_left=20,brightness=1.1,contrast=1.1,saturation=.8,fade_in=.4,fade_out=.4)
  b=s.EditRequest(ratio='original',frame_color='#000000',style=s.SubtitleStyle(enabled=False),clips=[c])
  result=s.render_edit(b,self.jid);out=s.media(result['id']);self.files.append(out);self.assertTrue(s.metadata(out)['audio'])
  levels=[]
  for at in (.03,.6,1.16):
   frame=self.make('.png');s.run(['-ss',at,'-i',out,'-frames:v','1',frame]);im=Image.open(frame).convert('RGB');levels.append(sum(im.getpixel((80,50))))
  self.assertLess(levels[0],levels[1]*.4);self.assertLess(levels[2],levels[1]*.4)
  audio=self.make('.wav');s.edit_audio(b,audio,self.jid)
  with wave.open(str(audio)) as f:rate=f.getframerate()*f.getnchannels();samples=array.array('h',f.readframes(f.getnframes()))
  def rms(a,z):
   part=samples[int(a*rate):int(z*rate)];return math.sqrt(sum(v*v for v in part)/len(part))
  self.assertLess(rms(.01,.05),rms(.5,.6)*.3);self.assertLess(rms(1.15,1.19),rms(.5,.6)*.3)
if __name__=='__main__':unittest.main(verbosity=2)
