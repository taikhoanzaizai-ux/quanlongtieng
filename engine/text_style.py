"""Render advanced typography with libass, including measured lines and vector backgrounds."""
import math,re,os
from pathlib import Path
from functools import lru_cache
from PIL import ImageFont

def color(value,opacity=1):
 if not re.fullmatch(r'#[0-9a-fA-F]{6}',value):raise ValueError('Màu chữ không hợp lệ.')
 return '&H'+f'{round((1-opacity)*255):02X}'+value[5:7]+value[3:5]+value[1:3]+'&'
def clean(text):return str(text).replace('\\','／').replace('{','（').replace('}','）').replace('\r','').replace('\n',r'\N')
def transform(text,mode):
 if mode=='upper':return text.upper()
 if mode=='lower':return text.lower()
 if mode=='title':return re.sub(r'(^|\s)(\S)',lambda m:m[1]+m[2].upper(),text.lower())
 return text
@lru_cache(maxsize=64)
def font_path(family,bold=False,italic=False):
 roots=[Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts',Path('/usr/share/fonts/truetype/liberation2'),Path('/usr/share/fonts/truetype/liberation'),Path('/usr/share/fonts/truetype/dejavu')]
 names={'arial':'Arial','georgia':'Georgia','verdana':'Verdana','tahoma':'Tahoma','courier new':'Courier New'}
 target=names.get(family.lower(),family).lower().replace(' ','')
 for root in roots:
  if not root.is_dir():continue
  candidates=list(root.glob('*.ttf'))+list(root.glob('*.otf'))
  ranked=[]
  for p in candidates:
   name=p.stem.lower().replace(' ','').replace('-','');score=0
   if name.startswith(target):score+=10
   if family.lower() in ('arial','tahoma','verdana') and 'liberationsans' in name:score+=8
   if family.lower()=='georgia' and 'liberationserif' in name:score+=8
   if family.lower()=='courier new' and 'liberationmono' in name:score+=8
   score+=2*(('bold' in name or name.endswith('bd'))==bold)+2*(('italic' in name or 'oblique' in name or name.endswith('i'))==italic)
   ranked.append((score,p))
  if ranked:
   score,p=max(ranked,key=lambda x:x[0])
   if score>=8:return str(p)
 return 'DejaVuSans.ttf'
def wrap(text,width,measure):
 lines=[]
 for para in text.split('\n'):
  line=''
  for word in para.split(' '):
   if line and measure(line+' '+word)>width:lines.append(line);line=word
   else:line+=(' ' if line else '')+word
  lines.append(line)
 return lines

def rounded_path(x,y,w,h,r):
 r=min(r,w/2,h/2);x2=x+w;y2=y+h
 # Cubic curves keep the background corner radius independent of the text outline.
 k=.55228475*r
 return f'm {x+r:.2f} {y:.2f} l {x2-r:.2f} {y:.2f} b {x2-r+k:.2f} {y:.2f} {x2:.2f} {y+r-k:.2f} {x2:.2f} {y+r:.2f} l {x2:.2f} {y2-r:.2f} b {x2:.2f} {y2-r+k:.2f} {x2-r+k:.2f} {y2:.2f} {x2-r:.2f} {y2:.2f} l {x+r:.2f} {y2:.2f} b {x+r-k:.2f} {y2:.2f} {x:.2f} {y2-r+k:.2f} {x:.2f} {y2-r:.2f} l {x:.2f} {y+r:.2f} b {x:.2f} {y+r-k:.2f} {x+r-k:.2f} {y:.2f} {x+r:.2f} {y:.2f}'

def colored_text(text,runs,mode):
 colors=[None]*len(text)
 for run in runs or []:
  a,b,ink=(run.start,run.end,run.color) if hasattr(run,'start') else (run['start'],run['end'],run['color'])
  for i in range(max(0,a),min(len(text),b)):colors[i]=ink
 result=[];inks=[];word_start=True
 for i,ch in enumerate(text):
  value=ch.upper() if mode=='upper' else ch.lower() if mode=='lower' else (ch.upper() if word_start else ch.lower()) if mode=='title' else ch
  word_start=ch.isspace();result.append(value);inks.extend([colors[i]]*len(value))
 return ''.join(result),inks

def line_colors(line,inks,s,karaoke_duration=None):
 if not any(inks):
  if karaoke_duration is None:return clean(line)
  words=line.split();length=max(1,sum(map(len,words)))
  return ' '.join('{'+r'\kf'+str(max(1,round(karaoke_duration*100*len(word)/length)))+'}'+clean(word) for word in words)
 out=[];previous=object();word_start=True;length=max(1,sum(len(w) for w in line.split()))
 for i,ch in enumerate(line):
  if karaoke_duration is not None and word_start and not ch.isspace():
   word=line[i:].split()[0];out.append('{'+r'\kf'+str(max(1,round(karaoke_duration*100*len(word)/length)))+'}')
  ink=inks[i] if i<len(inks) else None
  if ink!=previous:
   primary=ink or (s.accent if karaoke_duration is not None else s.color);secondary=ink or s.color
   out.append('{'+r'\1c'+color(primary,s.opacity)+r'\2c'+color(secondary,s.opacity)+'}');previous=ink
  out.append(clean(ch));word_start=ch.isspace()
 return ''.join(out)

def ass_text(path,caps,s,w,h,family):
 from_time=lambda t:f'{round(max(0,t)*100)//360000}:{round(max(0,t)*100)//6000%60:02}:{round(max(0,t)*100)//100%60:02}.{round(max(0,t)*100)%100:02}'
 family=re.sub(r'[,\n\r\\{}]','',family)[:120] or 'Arial';k=h/1080;size=s.size*k
 custom=Path(path).parent/'fonts/custom.ttf';metric=ImageFont.truetype(str(custom) if custom.is_file() else font_path(family,s.bold,s.italic),max(1,round(size)))
 spacing=(s.letter_spacing+(1 if s.effect=='cinema' else 0))*k
 measure=lambda text:float(metric.getlength(text))+max(0,len(text)-1)*spacing
 header=f'''[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{family},{size:.3f},{color(s.color,s.opacity)},{color(s.color,s.opacity)},{color(s.stroke,s.opacity)},{color(s.shadow_color,s.opacity)},{-1 if s.bold else 0},{-1 if s.italic else 0},{-1 if s.underline else 0},{-1 if s.strike else 0},{s.scale_x},{s.scale_y},{spacing:.3f},0,1,{s.stroke_width*k if s.stroke_enabled else 0},0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 rows=[];sx=s.scale_x/100;sy=s.scale_y/100;cx=w*s.x/100;cy=h*s.position/100
 def event(layer,start,end,tags,text):rows.append(f'Dialogue: {layer},{from_time(start)},{from_time(end)},Default,,0,0,0,,{{{tags}}}{text}')
 def block(start,end,text,inks):
  offset=0
  lines=wrap(text,w*s.max_width/100/sx,measure);widths=[measure(line)*sx for line in lines];maxwidth=max(widths,default=0);lh=size*s.line_spacing*sy
  positions=[]
  for i,width in enumerate(widths):
   x=cx-maxwidth/2 if s.align=='left' else cx+maxwidth/2-width if s.align=='right' else cx-width/2
   positions.append((x,cy+(i-(len(lines)-1)/2)*lh,width))
  origin=rf'\org({cx:.2f},{cy:.2f})\frz{-s.rotation}'
  fade=r'\fad(180,180)' if s.effect=='cinema' else ''
  if s.bg_enabled or s.effect=='box':
   px=s.bg_padding_x*k*sx;py=s.bg_padding_y*k*sy
   boxes=[(cx-maxwidth/2-px,cy-(len(lines)-1)*lh/2-size*.6*sy-py,maxwidth+2*px,(len(lines)-1)*lh+size*1.2*sy+2*py)] if s.bg_mode=='block' else [(x-px,y-size*.6*sy-py,width+2*px,size*1.2*sy+2*py) for x,y,width in positions]
   for x,y,bw,bh in boxes:
    tags=rf'\an7\pos(0,0){origin}\fscx100\fscy100\bord0\shad0\1c{color(s.bg_color)}\alpha{color("#000000",s.bg_opacity*s.opacity)[:4]}&\p1'+fade
    event(0,start,end,tags,rounded_path(x+s.bg_x*k*sx,y+s.bg_y*k*sy,bw,bh,s.bg_radius*k))
  for line,(x,y,width) in zip(lines,positions):
   pos=rf'\an5\pos({x+width/2:.2f},{y:.2f}){origin}'+fade
   if s.shadow_enabled:
    tags=rf'\an5\pos({x+width/2+s.shadow_x*k*sx:.2f},{y+s.shadow_y*k*sy:.2f}){origin}\bord0\shad0\blur{s.shadow_blur*k:.2f}\1c{color(s.shadow_color,s.shadow_opacity*s.opacity)}\alpha{color("#000000",s.shadow_opacity*s.opacity)[:4]}&'+fade
    event(1,start,end,tags,clean(line))
   if s.effect=='pop':pos+=rf'\fscx{s.scale_x*.75:.2f}\fscy{s.scale_y*.75:.2f}\t(0,180,\fscx{s.scale_x}\fscy{s.scale_y})'
   found=text.find(line,offset);begin=max(0,found);line_inks=inks[begin:begin+len(line)];offset=begin+len(line)
   value=line_colors(line,line_inks,s)
   if s.effect=='karaoke':
    value=line_colors(line,line_inks,s,end-start);pos+=r'\1c'+color(s.accent)
   event(2,start,end,pos,value)
 for caption in caps:
  if caption.end<=caption.start:continue
  text,inks=colored_text(caption.text,getattr(caption,"text_runs",[]),s.text_case)
  if s.effect=='typewriter' and text:
   dt=(caption.end-caption.start)/len(text)
   for i in range(1,len(text)+1):block(caption.start+(i-1)*dt,caption.start+i*dt,text[:i],inks[:i])
  else:block(caption.start,caption.end,text,inks)
 return header+'\n'.join(rows)+'\n'


def write_ass(path,caps,s,w,h,family):
 if not any(any(getattr(c,key,None) is not None for key in ('text_x','text_y','text_color','text_size')) for c in caps):
  return Path(path).write_text(ass_text(path,caps,s,w,h,family),encoding='utf-8-sig')
 header=None;rows=[]
 for caption in caps:
  updates={key:getattr(caption,field) for key,field in [('x','text_x'),('position','text_y'),('color','text_color'),('size','text_size')] if getattr(caption,field,None) is not None}
  style=s.model_copy(update=updates);fragment=ass_text(path,[caption],style,w,h,family)
  prefix,_,events=fragment.partition('Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
  if header is None:header=prefix+'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
  for row in events.splitlines():
   if not row.startswith('Dialogue:'):continue
   tags=rf'\fs{style.size*h/1080:.3f}'
   if row.startswith('Dialogue: 2,'):tags+=r'\1c'+color(style.color,style.opacity)+r'\2c'+color(style.color,style.opacity)
   row=row.replace(',,{',',,{'+tags,1);rows.append(row)
 Path(path).write_text((header or '')+'\n'.join(rows)+'\n',encoding='utf-8-sig')
