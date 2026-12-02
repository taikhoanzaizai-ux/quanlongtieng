"""Normalize one shared video URL without mistaking a profile for a video."""
import re,ipaddress,socket
from urllib.parse import urlparse,parse_qs
from urllib.request import Request,build_opener,HTTPRedirectHandler,HTTPCookieProcessor

def public_url(url):
 u=urlparse(url)
 if u.scheme not in ('http','https') or not u.hostname or u.username or u.password:raise ValueError('Link video HTTP/HTTPS không hợp lệ.')
 for info in socket.getaddrinfo(u.hostname,None):
  if not ipaddress.ip_address(info[4][0]).is_global:raise ValueError('Chỉ tải từ địa chỉ Internet công khai.')
 return url

def normalize_video_url(text):
 match=re.search(r'https?://[^\s<>"\u4e00-\u9fff]+',str(text).strip())
 if not match:raise ValueError('Dán link video hoặc nội dung Chia sẻ có đường dẫn HTTP/HTTPS.')
 url=match[0].rstrip('.,，。；;!！)）】]');u=urlparse(url);host=(u.hostname or '').lower()
 if host=='douyin.com' or host.endswith('.douyin.com'):
  query=parse_qs(u.query)
  video_id=next((query[k][0] for k in ('modal_id','aweme_id','item_id') if query.get(k)),None)
  path=re.fullmatch(r'/(?:video|share/video)/(\d{15,25})/?',u.path)
  if video_id is not None:
   if not re.fullmatch(r'\d{15,25}',video_id):raise ValueError('Mã video Douyin không hợp lệ. Sao chép lại link của riêng video.')
   return 'https://www.douyin.com/video/'+video_id
  if path:return 'https://www.douyin.com/video/'+path[1]
  if host!='v.douyin.com':raise ValueError('Đây là trang tài khoản/danh sách hoặc bài ảnh Douyin, chưa có mã video. Mở riêng video rồi dùng Chia sẻ → Sao chép liên kết.')
 return url

class PublicRedirects(HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  public_url(newurl)
  return super().redirect_request(req,fp,code,msg,headers,newurl)

def resolve_video_url(text,cookie_file=None):
 url=normalize_video_url(text);public_url(url)
 if urlparse(url).hostname=='v.douyin.com':
  handlers=[PublicRedirects()]
  if cookie_file:
   from http.cookiejar import MozillaCookieJar
   jar=MozillaCookieJar(str(cookie_file));jar.load(ignore_discard=True,ignore_expires=True);handlers.append(HTTPCookieProcessor(jar))
  with build_opener(*handlers).open(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as response:
   url=normalize_video_url(response.geturl())
  public_url(url)
 return url
