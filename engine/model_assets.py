"""Atomic, portable model downloads from the publishers' public release URLs."""
import json,shutil,tarfile,zipfile,time,uuid,re
from pathlib import Path,PurePosixPath,PureWindowsPath
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parent.parent
SEG_URL='https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-segmentation-models/sherpa-onnx-pyannote-segmentation-3-0.tar.bz2'
EMBED_URL='https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx'
TRANS_URL='https://argos-net.com/v1/translate-en_vi-1_9.argosmodel'

def download(url,path,report=print):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);part=path.with_name(path.name+'.part-'+uuid.uuid4().hex)
    try:
        with urlopen(Request(url,headers={'User-Agent':'QuanAutoLongTieng/2.3'}),timeout=60) as response,part.open('wb') as out:
            total=int(response.headers.get('Content-Length','0'));count=0;last=0
            while True:
                block=response.read(1024*1024)
                if not block:break
                out.write(block);count+=len(block)
                if time.monotonic()-last>2:report(f'Đang tải {path.name}: {count//1048576} MB'+(f' / {total//1048576} MB' if total else ''));last=time.monotonic()
            if not count or total and count!=total:raise RuntimeError('Tệp tải chưa đủ: '+path.name)
        part.replace(path)
    finally:part.unlink(missing_ok=True)

def speaker_paths(root=ROOT):
    base=Path(root)/'models/speakers-onnx'
    return base/'segmentation.onnx',base/'embedding.onnx'

def ensure_speakers(root=ROOT,report=print):
    seg,emb=speaker_paths(root);seg.parent.mkdir(parents=True,exist_ok=True)
    if not seg.is_file():
        archive=seg.parent/'segmentation.tar.bz2';download(SEG_URL,archive,report)
        try:
            with tarfile.open(archive,'r:bz2') as tar:
                member=next(m for m in tar.getmembers() if m.name.endswith('/model.onnx') and m.isfile())
                with tar.extractfile(member) as src:target=seg.with_suffix('.tmp');target.write_bytes(src.read())
                if target.stat().st_size<100000:raise RuntimeError('Model phân cảnh âm thanh không hợp lệ.')
                target.replace(seg)
                for item in tar.getmembers():
                    if item.isfile() and Path(item.name).name in ('LICENSE','README.md'):
                        with tar.extractfile(item) as src:(seg.parent/Path(item.name).name).write_bytes(src.read())
        finally:archive.unlink(missing_ok=True)
    if not emb.is_file():download(EMBED_URL,emb,report)
    return seg,emb

def normalize_language(code):
    return {'zh-CN':'zh','zh-cn':'zh','zh-TW':'zt','zh-tw':'zt','english':'en','vietnamese':'vi'}.get(str(code),str(code).lower())

def translation_catalog():
    return json.loads((Path(__file__).with_name('translation_catalog.json')).read_text(encoding='utf-8'))

def translation_route(source,target):
    source,target=normalize_language(source),normalize_language(target)
    if source==target:return []
    pairs={(p['from_code'],p['to_code']):p for p in translation_catalog()}
    if (source,target) in pairs:return [pairs[source,target]]
    if (source,'en') in pairs and ('en',target) in pairs:return [pairs[source,'en'],pairs['en',target]]
    raise ValueError(f'Chưa có model local cho {source} → {target}. Chọn Google hoặc Model/API; nếu chưa nhận ra ngôn ngữ, chọn Ngôn ngữ gốc trước.')

def translation_path(root=ROOT,source='en',target='vi'):
    source,target=normalize_language(source),normalize_language(target)
    packages=[p for p in translation_catalog() if (p['from_code'],p['to_code'])==(source,target)]
    if not packages:raise ValueError(f'Chưa có model dịch trực tiếp {source} → {target}.')
    version=packages[0]['package_version']
    if not re.fullmatch(r'[a-z]{2,3}',source) or not re.fullmatch(r'[a-z]{2,3}',target) or not re.fullmatch(r'[0-9.]+',version):raise ValueError('Mã model không hợp lệ.')
    return Path(root)/f'models/translation/{source}-{target}-{version}'

def translation_member_path(name):
    """ZIP names use '/', even on Windows. Validate before making a native Path."""
    rel=PurePosixPath(name)
    if not rel.parts or rel.is_absolute() or '..' in rel.parts or '\\' in name or ':' in name or PureWindowsPath(name).drive:
        raise ValueError('Đường dẫn model không an toàn.')
    return rel

def ensure_translation(root=ROOT,report=print,source='en',target='vi'):
    source,target=normalize_language(source),normalize_language(target)
    dest=translation_path(root,source,target)
    if (dest/'model/model.bin').is_file() and (dest/'sentencepiece.model').is_file() and (dest/'metadata.json').is_file():return dest
    package=next(p for p in translation_catalog() if (p['from_code'],p['to_code'])==(source,target))
    url=next(u for u in package['links'] if u.startswith('https://'))
    dest.parent.mkdir(parents=True,exist_ok=True);archive=dest.parent/(f'{source}-{target}-'+uuid.uuid4().hex+'.argosmodel');temp=dest.parent/('unpack-'+uuid.uuid4().hex);temp.mkdir()
    try:
        report(f'Chuẩn bị model {source} → {target}; lần đầu cần Internet, lần sau dùng lại trên máy.')
        download(url,archive,report)
        with zipfile.ZipFile(archive) as z:
            names=z.namelist();meta=next(n for n in names if n.endswith('/metadata.json') or n=='metadata.json');prefix=meta[:-len('metadata.json')]
            info=json.loads(z.read(meta))
            if (info.get('from_code'),info.get('to_code'))!=(source,target):raise RuntimeError('Gói dịch không đúng cặp ngôn ngữ đã chọn.')
            for name in names:
                if not name.startswith(prefix) or name.endswith('/'):continue
                rel=translation_member_path(name[len(prefix):])
                if rel.parts[0] not in ('model','metadata.json','sentencepiece.model','LICENSE','LICENSE.txt','README.md'):continue
                item=z.getinfo(name)
                if item.file_size>1024**3:raise ValueError('Model quá lớn.')
                target_path=temp.joinpath(*rel.parts);target_path.parent.mkdir(parents=True,exist_ok=True)
                with z.open(name) as src,target_path.open('wb') as out:shutil.copyfileobj(src,out)
        if not (temp/'model/model.bin').is_file() or not (temp/'sentencepiece.model').is_file():raise RuntimeError('Gói dịch thiếu trọng số/tokenizer được hỗ trợ. Chọn Google hoặc API cho cặp này.')
        if dest.exists():shutil.rmtree(dest)
        temp.rename(dest)
        return dest
    finally:archive.unlink(missing_ok=True);shutil.rmtree(temp,ignore_errors=True)
