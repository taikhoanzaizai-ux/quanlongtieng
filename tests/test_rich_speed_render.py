import sys,unittest,uuid,tempfile
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import server as s
from text_style import write_ass
class RichSpeedRenderTests(unittest.TestCase):
 def setUp(self):
  self.created=[];self.jid=uuid.uuid4().hex;s.JOBS[self.jid]={'status':'running'}
 def path(self,ext):
  p=s.newpath(ext);self.created.append(p);return p
 def tearDown(self):
  for p in self.created:p.unlink(missing_ok=True)
 def test_speed_changes_video_and_audio_together_for_fast_and_slow(self):
  src=self.path('.mp4');s.run(['-f','lavfi','-i','color=c=red:s=160x90:r=30:d=1','-f','lavfi','-i','color=c=blue:s=160x90:r=30:d=1','-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=2','-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0[v]','-map','[v]','-map','2:a','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',src])
  for rate in (2,.5):
   with self.subTest(rate=rate):
    duration=2/rate;req=s.EditRequest(clips=[s.EditClip(id='v',kind='video',media=src.name,start=.4,duration=duration,speed=rate)],captions=[],style=s.SubtitleStyle(enabled=False),ratio='original')
    out=s.media(s.render_edit(req,self.jid)['id']);self.created.append(out);self.assertAlmostEqual(s.metadata(out)['duration'],duration+.4,delta=.12)
    for t,red in ((.4+.5/rate,True),(.4+1.5/rate,False)):
     png=self.path('.png');s.run(['-ss',t,'-i',out,'-frames:v','1',png]);r,g,b=Image.open(png).convert('RGB').getpixel((80,45));self.assertGreater(r if red else b,150);self.assertLess(b if red else r,60)
    wav=self.path('.wav');s.run(['-i',out,'-vn','-ac','1','-ar','16000',wav]);import soundfile as sf,numpy as np
    audio,sr=sf.read(wav);self.assertAlmostEqual(len(audio)/sr,duration+.4,delta=.12);self.assertLess(float(np.max(np.abs(audio[:int(.3*sr)]))),.005);block=audio[int(.55*sr):int(.95*sr)];freq=np.fft.rfftfreq(len(block),1/sr)[np.abs(np.fft.rfft(block)).argmax()];self.assertAlmostEqual(freq,440,delta=10)
 def test_partial_caption_colors_are_in_export_and_escaped(self):
  src=self.path('.mp4');s.run(['-f','lavfi','-i','color=c=black:s=320x180:r=30','-t','1','-c:v','libx264','-pix_fmt','yuv420p',src])
  cap=s.Caption(start=0,end=1,text='ABCD',text_runs=[s.TextRun(start=0,end=2,color='#ff0000'),s.TextRun(start=2,end=4,color='#00ff00')],original='SOURCE',speaker='A')
  req=s.EditRequest(clips=[s.EditClip(id='v',kind='video',media=src.name,duration=1)],captions=[cap],style=s.SubtitleStyle(size=120,position=50,shadow_enabled=False,stroke_enabled=False),ratio='original');out=s.media(s.render_edit(req,self.jid)['id']);self.created.append(out)
  png=self.path('.png');s.run(['-ss','0.5','-i',out,'-frames:v','1',png]);pixels=list(Image.open(png).convert('RGB').getdata());self.assertGreater(sum(r>150 and g<70 and b<70 for r,g,b in pixels),30);self.assertGreater(sum(g>150 and r<70 and b<70 for r,g,b in pixels),30)
  self.assertEqual(s.remap([cap],[s.Scene(start=0,end=1)])[0].text_runs[0].color,'#ff0000')
  with tempfile.TemporaryDirectory() as d:
   for effect in ('classic','karaoke','typewriter','pop'):
    path=Path(d)/'sub.ass';write_ass(path,[cap],s.SubtitleStyle(effect=effect),320,180,'Arial');text=path.read_text(encoding='utf-8-sig');self.assertIn('\\1c&h000000ff&',text.lower());self.assertIn('\\1c&h0000ff00&',text.lower())
if __name__=='__main__':unittest.main()
