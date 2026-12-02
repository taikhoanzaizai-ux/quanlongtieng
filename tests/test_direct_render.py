import sys,unittest,uuid,struct
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import server as s
class DirectRenderTests(unittest.TestCase):
 def test_caption_position_color_survive_remap_and_export_individually(self):
  jid=uuid.uuid4().hex;s.JOBS[jid]={'status':'running'};created=[]
  def path(ext):
   p=s.newpath(ext);created.append(p);return p
  caps=[s.Caption(start=0,end=.6,text='TEST',text_x=25,text_y=25,text_color='#ff0000',original='SOURCE',speaker='A'),s.Caption(start=.6,end=1.2,text='TEST',text_x=75,text_y=75,text_color='#00ff00'),s.Caption(start=1.2,end=1.8,text='TEST')]
  mapped=s.remap(caps,[s.Scene(start=0,end=1.8)]);self.assertEqual(mapped[0].text_color,'#ff0000');self.assertEqual(mapped[0].text_x,25);self.assertEqual(mapped[0].speaker,'A');self.assertEqual(mapped[0].original,'SOURCE')
  try:
   src=path('.mp4');s.run(['-f','lavfi','-i','color=c=black:s=320x180:r=30','-t','1.8','-c:v','libx264','-pix_fmt','yuv420p',src])
   req=s.EditRequest(clips=[s.EditClip(id='v',kind='video',media=src.name,duration=1.8)],captions=caps,style=s.SubtitleStyle(size=120,position=50,stroke_enabled=False,shadow_enabled=False),ratio='original')
   out=s.media(s.render_edit(req,jid)['id']);created.append(out)
   for time,color,box in [(.3,'red',(35,20,125,70)),(.9,'green',(195,110,285,160)),(1.5,'white',(115,65,205,115))]:
    png=path('.png');s.run(['-ss',str(time),'-i',out,'-frames:v','1',png]);image=Image.open(png).convert('RGB');pixels=list(image.crop(box).getdata())
    count=sum((r>150 and g<70 and b<70) if color=='red' else (g>150 and r<70 and b<70) if color=='green' else (min(r,g,b)>150) for r,g,b in pixels)
    self.assertGreater(count,25,color)
  finally:
   for p in created:p.unlink(missing_ok=True)
 def test_real_gui_executable_has_x64_gui_icon_and_version_resources(self):
  root=Path(__file__).resolve().parents[1];data=(root/'Quân Auto Lồng Tiếng.exe').read_bytes();self.assertEqual(data[:2],b'MZ');pe=struct.unpack_from('<I',data,0x3c)[0];self.assertEqual(data[pe:pe+4],b'PE\0\0');self.assertEqual(struct.unpack_from('<H',data,pe+4)[0],0x8664)
  opt=pe+24;self.assertEqual(struct.unpack_from('<H',data,opt)[0],0x20b);self.assertEqual(struct.unpack_from('<H',data,opt+68)[0],2)
  rva,size=struct.unpack_from('<II',data,opt+112+16);self.assertGreater(size,0);section=opt+struct.unpack_from('<H',data,pe+20)[0];offset=None
  for i in range(struct.unpack_from('<H',data,pe+6)[0]):
   pos=section+40*i;vsize,va,rawsize,raw=struct.unpack_from('<IIII',data,pos+8)
   if va<=rva<va+max(vsize,rawsize):offset=raw+rva-va
  self.assertIsNotNone(offset);named,ids=struct.unpack_from('<HH',data,offset+12);types={struct.unpack_from('<I',data,offset+16+i*8)[0] for i in range(named+ids)};self.assertTrue({3,14,16}.issubset(types))
if __name__=='__main__':unittest.main()
