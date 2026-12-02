import unittest,sys,tempfile,uuid
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import server as s
from text_style import transform

class CreativeRenderTests(unittest.TestCase):
 def setUp(self):self.created=[];self.jid=uuid.uuid4().hex;s.JOBS[self.jid]={'status':'running'}
 def tearDown(self):
  for p in self.created:p.unlink(missing_ok=True)
 def path(self,ext):
  p=s.newpath(ext);self.created.append(p);return p
 def frame(self,path,time=.5):
  png=self.path('.png');s.run(['-ss',str(time),'-i',path,'-frames:v','1',png]);return Image.open(png).convert('RGB')
 def source(self):
  p=self.path('.mp4');s.run(['-f','lavfi','-i','color=c=blue:s=320x180:r=30','-vf','drawbox=x=130:y=78:w=60:h=22:color=white:t=fill','-t','1.2','-c:v','libx264','-pix_fmt','yuv420p',p]);return p
 def test_delogo_only_during_requested_interval_and_keeps_new_text(self):
  source=self.source();region=s.EraseRegion(x=30,y=30,width=40,height=40,start=.3,end=.8)
  req=s.EditRequest(clips=[s.EditClip(id='v',kind='video',media=source.name,duration=1.2)],erase_regions=[region],ratio='original',style=s.SubtitleStyle(enabled=False))
  out=s.media(s.render_edit(req,self.jid)['id']);self.created.append(out)
  before=self.frame(out,.1).getpixel((150,85));during=self.frame(out,.5).getpixel((150,85));after=self.frame(out,1).getpixel((150,85))
  self.assertGreater(min(before),210);self.assertGreater(min(after),210);self.assertLess(during[0],30);self.assertGreater(during[2],200)
  # A new red caption is composited after the removal step, inside the erased region.
  req=req.model_copy(update={'captions':[s.Caption(start=0,end=1.2,text='NEW')],'style':s.SubtitleStyle(size=120,color='#ff0000',stroke_enabled=False,shadow_enabled=False,position=50)})
  out=s.media(s.render_edit(req,self.jid)['id']);self.created.append(out);image=self.frame(out)
  self.assertGreater(sum(r>150 and g<80 and b<80 for r,g,b in image.crop((95,50,225,130)).getdata()),30)
 def test_blur_cover_multiple_and_boundary_regions_export(self):
  source=self.source()
  regions=[s.EraseRegion(x=35,y=38,width=30,height=24,method='blur'),s.EraseRegion(x=0,y=0,width=8,height=10,method='cover',color='#ff0000'),s.EraseRegion(x=99,y=99,width=20,height=20,method='delogo')]
  req=s.EditRequest(clips=[s.EditClip(id='v',kind='video',media=source.name,duration=.8)],erase_regions=regions,ratio='original',style=s.SubtitleStyle(enabled=False))
  out=s.media(s.render_edit(req,self.jid)['id']);self.created.append(out);image=self.frame(out)
  r,g,b=image.getpixel((10,10));self.assertGreater(r,180);self.assertLess(b,80)
 def test_disabled_removal_and_invalid_interval(self):
  filters,last=s.erase_filters('in',[s.EraseRegion(x=0,y=0,width=20,height=20,enabled=False)],320,180);self.assertEqual(filters,[]);self.assertEqual(last,'in')
  with self.assertRaisesRegex(ValueError,'kết thúc'):s.erase_filters('in',[s.EraseRegion(x=0,y=0,width=20,height=20,start=4,end=2)],320,180)
 def test_advanced_text_export_has_rounded_background_and_case_without_changing_source(self):
  caption=s.Caption(start=0,end=1,text='Chữ Việt\nDòng hai')
  style=s.SubtitleStyle(size=110,bg_enabled=True,bg_color='#00ff00',bg_opacity=1,bg_radius=20,bg_padding_x=30,bg_padding_y=20,rotation=12,underline=True,strike=True,text_case='upper',letter_spacing=3,line_spacing=1.7,position=50,shadow_color='#ff0000',shadow_blur=8)
  ass=self.path('.ass');s.write_ass(ass,[caption],style,640,360,'Arial');text=ass.read_text(encoding='utf-8-sig')
  self.assertIn('CHỮ VIỆT',text);self.assertEqual(caption.text,'Chữ Việt\nDòng hai');self.assertIn('\\frz-12',text)
  png=self.path('.png');s.run(['-f','lavfi','-i','color=c=black:s=640x360:d=1','-vf',f'ass={ass}','-frames:v','1',png])
  image=Image.open(png).convert('RGB');green=[(i%640,i//640) for i,(r,g,b) in enumerate(image.getdata()) if g>160 and r<80 and b<80]
  self.assertGreater(len(green),1000);self.assertGreater(max(y for x,y in green)-min(y for x,y in green),50)
 def test_legacy_renderer_honors_removal_and_styles(self):
  source=self.source();req=s.Render(video=source.name,ratio='original',erase_regions=[s.EraseRegion(x=30,y=30,width=40,height=40)],style=s.SubtitleStyle(enabled=False))
  out=s.media(s.render_video(req,self.jid)['id']);self.created.append(out);r,g,b=self.frame(out).getpixel((150,85));self.assertLess(r,35);self.assertGreater(b,180)
 def test_uploaded_font_is_converted_and_rendered_with_advanced_style(self):
  from text_style import font_path
  from fontTools.ttLib import TTFont
  from PIL import ImageFont
  source=self.source();font=self.path('.ttf');original=ImageFont.truetype(font_path('Arial'),24).path
  if not Path(original).is_file():self.skipTest('No system font file for upload fixture')
  font.write_bytes(Path(original).read_bytes())
  req=s.EditRequest(clips=[s.EditClip(id='v',kind='video',media=source.name,duration=.6)],captions=[s.Caption(start=0,end=.6,text='Font tải lên')],font=font.name,ratio='original',style=s.SubtitleStyle(size=110,color='#ffff00',bg_enabled=True,bg_color='#000000',underline=True))
  out=s.media(s.render_edit(req,self.jid)['id']);self.created.append(out);image=self.frame(out,.3)
  self.assertGreater(sum(r>160 and g>160 and b<80 for r,g,b in image.getdata()),15)
 def test_unicode_case_rules(self):
  self.assertEqual(transform('tiếng VIỆT','upper'),'TIẾNG VIỆT');self.assertEqual(transform('TIẾNG việt','title'),'Tiếng Việt')
if __name__=='__main__':unittest.main()
