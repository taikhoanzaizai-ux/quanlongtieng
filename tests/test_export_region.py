import unittest,sys,uuid
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import server as s

class ExportRegionTests(unittest.TestCase):
 def test_real_region_has_correct_frames_audio_duration_and_caption_time(self):
  created=[];jid=uuid.uuid4().hex;s.JOBS[jid]={'status':'running'}
  def path(ext):
   p=s.newpath(ext);created.append(p);return p
  try:
   video=path('.mp4');audio=path('.wav')
   s.run(['-f','lavfi','-i','color=c=red:s=320x180:r=30:d=0.8','-f','lavfi','-i','color=c=blue:s=320x180:r=30:d=0.8','-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0[v]','-map','[v]','-c:v','libx264','-pix_fmt','yuv420p',video])
   s.run(['-f','lavfi','-i','sine=frequency=800:sample_rate=48000:duration=1.6',audio])
   req=s.EditRequest(clips=[s.EditClip(kind='video',media=video.name,duration=1.6),s.EditClip(kind='audio',media=audio.name,duration=1.6,volume=.5)],captions=[s.Caption(start=.9,end=1.4,text='REGION')],style=s.SubtitleStyle(size=80,color='#ffff00',position=50,stroke_enabled=False,shadow_enabled=False),ratio='original',export_start=.9,export_end=1.4)
   result=s.render_edit(req,jid);out=s.media(result['id']);created.append(out);self.assertAlmostEqual(s.metadata(out)['duration'],.5,delta=.08)
   png=path('.png');s.run(['-ss','0.2','-i',out,'-frames:v','1',png]);pixels=np.asarray(Image.open(png).convert('RGB'));self.assertGreater(float(pixels[:,:,2].mean()),120);self.assertGreater(int(((pixels[:,:,0]>150)&(pixels[:,:,1]>150)&(pixels[:,:,2]<100)).sum()),30)
   wav=path('.wav');s.run(['-i',out,'-vn','-ac','1','-ar','48000','-c:a','pcm_s16le',wav]);import wave
   with wave.open(str(wav)) as f:signal=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)/32768
   self.assertGreater(float(np.sqrt(np.mean(signal**2))),.025);self.assertLess(float(np.sqrt(np.mean(signal**2))),.06)
   req.export_start=1.5;req.export_end=1.2
   with self.assertRaisesRegex(ValueError,'Vùng xuất'):s.render_edit(req,jid)
  finally:
   for p in created:p.unlink(missing_ok=True)

if __name__=='__main__':unittest.main()
