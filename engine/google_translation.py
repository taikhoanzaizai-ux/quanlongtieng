"""Google web translation with finite network timeouts and two response formats."""
import json
from urllib.parse import urlencode
from urllib.request import Request,urlopen

def translate(text,source,target):
    headers={'User-Agent':'Mozilla/5.0 QuanAutoLongTieng/2.5'}
    try:
        query=urlencode({'client':'gtx','sl':source,'tl':target,'dt':'t','q':text})
        request=Request('https://translate.googleapis.com/translate_a/single?'+query,headers=headers)
        with urlopen(request,timeout=20) as response:data=json.load(response)
        output=''.join(part[0] for part in data[0] if part and isinstance(part[0],str)).strip()
        if not output:raise RuntimeError('Google trả bản dịch rỗng.')
        return output
    except Exception as first:
        # Alternate public web format; both routes may still be blocked by Google/network.
        try:
            from bs4 import BeautifulSoup
            query=urlencode({'sl':source,'tl':target,'q':text})
            with urlopen(Request('https://translate.google.com/m?'+query,headers=headers),timeout=20) as response:html=response.read()
            node=BeautifulSoup(html,'html.parser').select_one('.result-container, .t0')
            output=node.get_text(' ',strip=True) if node else ''
            if not output:raise RuntimeError('Không tìm thấy nội dung dịch trong phản hồi Google.')
            return output
        except Exception as second:raise RuntimeError(f'Google chưa truy cập được: {first}; {second}. Thử model trên máy hoặc kiểm tra Internet.') from second
