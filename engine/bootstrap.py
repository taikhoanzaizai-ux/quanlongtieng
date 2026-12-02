"""Standard-library launcher: visible installs, separate startup log, readiness before browser."""
from __future__ import annotations
import argparse, datetime, hashlib, importlib.util, json, os, platform, queue, shutil, socket, struct, subprocess, sys, threading, time, traceback, uuid, webbrowser
from pathlib import Path
from urllib.request import build_opener, ProxyHandler

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'engine'))
from revoice_paths import configure,portable_environment,hidden_process
APP_NAME='Quân Auto Lồng Tiếng'
from updater import RESTART_CODE, installed_version
VERSION=installed_version(ROOT)
SERVICE='revoice-studio'
CORE=('fastapi','uvicorn','python-multipart','imageio-ffmpeg','fonttools','pillow')
ALL=CORE+('faster-whisper','deep-translator','yt-dlp','vieneu','numpy','soundfile','sherpa-onnx','onnxruntime','huggingface-hub','sentencepiece','ctranslate2','socksio')
PROBE=r'''import sys,struct,json,importlib.metadata as m
packages={}
for name in NAMES:
 try:packages[name]=m.version(name)
 except m.PackageNotFoundError:packages[name]=None
error=None
try:
 import fastapi,uvicorn,multipart
except Exception as e:error=type(e).__name__+': '+str(e)
print(json.dumps({'python':sys.version.split()[0],'bits':struct.calcsize('P')*8,'executable':sys.executable,'packages':packages,'core_error':error}))
'''

class Log:
    def __init__(self,root):
        self.path=Path(root)/'logs'/'khoi_dong.log';self.path.parent.mkdir(parents=True,exist_ok=True)
        # Keep previous runs, with a visible start boundary. No install log dump.
        self.file=self.path.open('a',encoding='utf-8',buffering=1);self.lock=threading.Lock()
        self.say('\n'+'='*60+'\n'+APP_NAME+' '+VERSION+' | '+datetime.datetime.now().isoformat(timespec='seconds'))
    def say(self,text):
        with self.lock:
            print(text,flush=True);self.file.write(str(text)+'\n')
    def close(self):self.file.close()

def probe_python(executable):
    code='NAMES='+repr(ALL)+'\n'+PROBE
    result=subprocess.run([str(executable),'-u','-c',code],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',errors='replace',timeout=45,**hidden_process())
    if result.returncode:raise RuntimeError('Python không chạy được. '+result.stderr[-1800:])
    try:return json.loads(result.stdout.strip().splitlines()[-1])
    except (ValueError,IndexError) as e:raise RuntimeError('Không đọc được thông tin môi trường Python. '+result.stdout[-800:]) from e

def venv_python(root):return Path(root)/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')

def run_visible(command,root,log,install_log=None,heartbeat=10):
    """Pump merged output without waiting for pip to finish before displaying it."""
    env={**os.environ,**configure(root,activate=False),'PYTHONUTF8':'1','PYTHONUNBUFFERED':'1','PIP_NO_INPUT':'1','PIP_DISABLE_PIP_VERSION_CHECK':'1'}
    outlog=Path(install_log).open('a',encoding='utf-8',buffering=1) if install_log else None
    process=subprocess.Popen(list(map(str,command)),cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',bufsize=1,env=env,**hidden_process())
    q=queue.Queue()
    def read():
        try:
            for line in process.stdout:q.put(line.rstrip('\r\n'))
        finally:q.put(None)
    thread=threading.Thread(target=read,daemon=True);thread.start();done=False;start=time.monotonic()
    try:
        while not done:
            try:line=q.get(timeout=heartbeat)
            except queue.Empty:
                log.say(f'  Vẫn đang xử lý ({int(time.monotonic()-start)} giây). Khi tải/cài gói lớn có thể cần vài phút.');continue
            if line is None:done=True;continue
            log.say(line)
            if outlog:outlog.write(line+'\n')
        code=process.wait()
        if code:raise RuntimeError(f'Lệnh cài/kiểm tra kết thúc với mã {code}. Xem các dòng lỗi ngay phía trên và logs/cai_dat.log.')
        return code
    except BaseException:
        if process.poll() is None:
            process.terminate()
            try:process.wait(timeout=8)
            except subprocess.TimeoutExpired:process.kill();process.wait()
        raise
    finally:
        process.stdout.close();thread.join(timeout=1)
        if outlog:outlog.close()

def check_files(root):
    required=['dist/media-import.js','engine/download_links.py','dist/direct-text.js','dist/text-tools.js','dist/erase-tools.js','dist/creative-tools-ui.js','dist/creative-tools.css','engine/text_style.py','dist/app.ico','dist/voice-genders.json','engine/speaker_groups.py','engine/google_translation.py','engine/translation_catalog.json','dist/translation-panel.js','engine/model_assets.py','engine/local_translation.py','engine/prepare_models.py','dist/voice-routing.js','engine/voice_gender.py','dist/dialogue.js','engine/dialogue.py','engine/speaker_worker.py','engine/requirements-speakers.txt','engine/server.py','engine/requirements.txt','engine/requirements-core.txt','dist/index.html','dist/app.js','dist/style.css','dist/providers.json','dist/providers.js','dist/rewrite.js','dist/appearance.css','dist/theme.js','dist/frame-utils.js','dist/editor.js','dist/editor-math.js','dist/editor.css','dist/workspace.js','dist/workspace.css','engine/revoice_paths.py','Quân Auto Lồng Tiếng.exe']
    missing=[name for name in required if not (Path(root)/name).is_file()]
    if missing:raise RuntimeError('Gói giải nén thiếu tệp: '+', '.join(missing)+'. Giải nén lại toàn bộ gói mới vào cùng một thư mục; không chạy riêng EXE ngay bên trong ZIP.')
    try:json.loads((Path(root)/'dist/providers.json').read_text(encoding='utf-8'))
    except (ValueError,OSError) as e:raise RuntimeError('Không đọc được dist/providers.json. Giải nén lại gói đầy đủ.') from e

def setup_python(root,log,no_install=False,repair=False,update_all=False):
    exe=venv_python(root)
    if exe.is_file():
        try:info=probe_python(exe)
        except Exception as e:
            raise RuntimeError('Môi trường .venv cũ không chạy được: '+str(e)+'\nHãy đổi tên thư mục .venv thành .venv-cu rồi mở Quân Auto Lồng Tiếng.exe để tạo môi trường mới. Không cần xóa models hoặc data.') from e
        log.say('[1/5] Dùng lại môi trường đã cài: Python '+info['python']+' ('+str(info['bits'])+' bit).')
    elif no_install:
        exe=Path(sys.executable);info=probe_python(exe);log.say('[1/5] Chế độ kiểm tra, dùng Python hiện tại.')
    else:
        if sys.version_info[:2] not in ((3,11),(3,12)) or struct.calcsize('P')!=8:
            raise RuntimeError('Cần Python 3.11 x64 (khuyên dùng) hoặc 3.12 x64. Cài Python 3.11 x64 và bật Python Launcher/Add Python to PATH, rồi mở lại Quân Auto Lồng Tiếng.exe.')
        log.say('[1/5] Tạo môi trường .venv...')
        run_visible([sys.executable,'-u','-m','venv',str(Path(root)/'.venv')],root,log)
        exe=venv_python(root);info=probe_python(exe)
    if info['bits']!=64:raise RuntimeError('Môi trường .venv đang dùng Python 32 bit. Cần tạo lại bằng Python 3.11 x64.')
    missing=[name for name in ALL if not info['packages'].get(name)]
    if no_install:
        if info['core_error']:raise RuntimeError('Thiếu/hỏng thư viện khởi động: '+info['core_error'])
        return exe,info
    if repair or update_all or info['core_error'] or missing:
        req='engine/requirements.txt' if missing or update_all else 'engine/requirements-core.txt'
        log.say('[2/5] '+('Cài các thư viện còn thiếu: '+', '.join(missing) if missing else 'Sửa thư viện khởi động...'))
        log.say('  Tiến trình pip hiển thị trực tiếp. Không tải lại model/không xóa dữ liệu của bạn.')
        args=[exe,'-u','-m','pip','install','--no-input','--progress-bar','off','--timeout','30','--retries','2']
        if repair or update_all or info['core_error']:args+=['--upgrade']
        run_visible([*args,'-r',str(Path(root)/req)],root,log,Path(root)/'logs/cai_dat.log')
        info=probe_python(exe)
        if info['core_error']:raise RuntimeError('Cài xong nhưng không nhập được thư viện khởi động: '+info['core_error'])
        (Path(root)/'.venv'/'.installed').write_text('installed\n',encoding='utf-8')
    else:log.say('[2/5] Thư viện đã cài đủ. Bỏ qua bước tải/cài lại.')
    return exe,info

def setup_models(exe,root,log,no_install=False):
    if no_install:return
    log.say('[3/5] Tự chuẩn bị model người nói, Nam/Nữ và bộ dịch đa ngôn ngữ (model bổ sung tự tải khi dùng). Lần đầu cần Internet; dữ liệu lưu cạnh tool.')
    try:run_visible([exe,'-u',str(Path(root)/'engine/prepare_models.py')],root,log,Path(root)/'logs/model_setup.log')
    except Exception as e:log.say('CHƯA TẢI ĐỦ MODEL: '+str(e)+'\nVẫn mở giao diện. Khi có Internet, bấm Chuẩn bị model hoặc mở lại phần mềm; tệp đã tải được giữ lại.')

def root_id(root):return hashlib.sha256(str(Path(root).resolve()).encode('utf-8')).hexdigest()[:16]

def read_health(port,timeout=.7):
    try:
        with build_opener(ProxyHandler({})).open(f'http://127.0.0.1:{port}/api/health',timeout=timeout) as r:return json.load(r)
    except Exception:return None

def choose_port(root,first=8765,last=8785):
    for port in range(first,last+1):
        try:
            with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as sock:
                sock.bind(('127.0.0.1',port))
            return port,False
        except OSError:
            data=read_health(port,.25)
            if data and data.get('service')==SERVICE and data.get('version')==VERSION and data.get('root_id')==root_id(root):return port,True
    raise RuntimeError(f'Không tìm được cổng trống từ {first} đến {last}. Đóng phiên Revoice Studio cũ nếu không dùng rồi thử lại.')

class ServerSession:
    def __init__(self,python,root,log):self.python=python;self.root=Path(root);self.log=log;self.process=None;self.reader=None;self.lines=[];self.boot_id=uuid.uuid4().hex
    def start(self,port,timeout=60):
        env={**os.environ,**configure(self.root,activate=False),'PYTHONUTF8':'1','PYTHONUNBUFFERED':'1','REVOICE_PORT':str(port),'REVOICE_BOOT_ID':self.boot_id}
        self.process=subprocess.Popen([str(self.python),'-u',str(self.root/'engine/server.py')],cwd=self.root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',bufsize=1,env=env,**hidden_process())
        def read():
            for line in self.process.stdout:
                line=line.rstrip('\r\n');self.lines.append(line);self.lines=self.lines[-50:];self.log.say(line)
        self.reader=threading.Thread(target=read,daemon=True);self.reader.start();start=time.monotonic();next_note=8
        while time.monotonic()-start<timeout:
            if self.process.poll() is not None:
                self.reader.join(timeout=2)
                raise RuntimeError('Bộ xử lý đã thoát trước khi sẵn sàng (mã '+str(self.process.returncode)+'). Xem traceback/lỗi ngay phía trên; log được giữ tại logs/khoi_dong.log.')
            data=read_health(port)
            if data and data.get('service')==SERVICE and data.get('boot_id')==self.boot_id:return data
            if time.monotonic()-start>next_note:
                self.log.say('[4/5] Đang đợi bộ xử lý trả trạng thái sẵn sàng...');next_note+=8
            time.sleep(.25)
        self.stop();raise RuntimeError('Bộ xử lý chưa sẵn sàng sau '+str(timeout)+' giây. Xem logs/khoi_dong.log; chưa mở trình duyệt.')
    def stop(self):
        if self.process is not None:
            if self.process.poll() is None:
                self.process.terminate()
                try:self.process.wait(timeout=8)
                except subprocess.TimeoutExpired:self.process.kill();self.process.wait()
            if self.reader:self.reader.join(timeout=2)
            if self.process.stdout:self.process.stdout.close()

def diagnose(root,log):
    log.say('CHẾ ĐỘ KIỂM TRA: không cài lại và không mở trình duyệt.')
    try:check_files(root);log.say('Các tệp chương trình: đầy đủ.')
    except Exception as e:log.say('LỖI TỆP: '+str(e))
    log.say('Windows/Python đang gọi: '+platform.platform()+' | '+platform.python_version()+' | '+str(struct.calcsize('P')*8)+' bit')
    exe=venv_python(root)
    if not exe.is_file():log.say('Chưa tìm thấy môi trường .venv.');return 1
    try:info=probe_python(exe);log.say(json.dumps(info,ensure_ascii=False,indent=2))
    except Exception as e:log.say('LỖI MÔI TRƯỜNG: '+str(e));return 1
    try:port,running=choose_port(root);log.say('Cổng khả dụng: '+str(port)+(' (studio đang chạy)' if running else ' (còn trống)'))
    except Exception as e:log.say(str(e))
    log.say('Để lấy đúng lỗi server, mở Quân Auto Lồng Tiếng.exe rồi gửi file logs/khoi_dong.log nếu còn lỗi.')
    return 0

def open_app(url,root,log):
    # Existing browser installation is read-only; its app profile/cache is local.
    if os.name!='nt':return webbrowser.open(url)
    root=Path(root).resolve();candidates=[]
    for key in ('ProgramFiles(x86)','ProgramFiles'):
        base=os.environ.get(key)
        if base:
            candidates.extend([Path(base)/'Microsoft/Edge/Application/msedge.exe',Path(base)/'Google/Chrome/Application/chrome.exe'])
    for name in ('msedge.exe','chrome.exe'):
        found=shutil.which(name)
        if found:candidates.append(Path(found))
    browser=next((p for p in candidates if p.is_file()),None)
    if not browser:
        log.say('Không tìm thấy Edge/Chrome để mở cửa sổ phần mềm. Mở thủ công '+url+' trong trình duyệt của bạn.');return False
    profile=root/'runtime/browser';profile.mkdir(parents=True,exist_ok=True)
    # Load the new interface when the launcher reuses an existing browser profile.
    app_url=f'{url}/?app_version={VERSION}'
    subprocess.Popen([str(browser),'--app='+app_url,'--user-data-dir='+str(profile),'--disk-cache-dir='+str(root/'runtime/cache/browser'),'--no-first-run','--no-default-browser-check'],cwd=root,env={**os.environ,**configure(root,activate=False)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return True

def _main(argv=None):
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    parser=argparse.ArgumentParser();parser.add_argument('--diagnose',action='store_true');parser.add_argument('--repair',action='store_true');parser.add_argument('--update-all',action='store_true');parser.add_argument('--no-install',action='store_true');parser.add_argument('--no-browser',action='store_true');parser.add_argument('--smoke-test',action='store_true');args=parser.parse_args(argv)
    log=Log(ROOT);session=None
    try:
        if args.diagnose:return diagnose(ROOT,log)
        check_files(ROOT);exe,info=setup_python(ROOT,log,args.no_install,args.repair,args.update_all)
        port,running=choose_port(ROOT);url=f'http://127.0.0.1:{port}'
        if running:
            log.say('Studio trong thư mục này đang chạy: '+url)
            if not args.no_browser and not args.smoke_test:open_app(url,ROOT,log)
            return 0
        setup_models(exe,ROOT,log,args.no_install)
        if port!=8765:log.say('Cổng 8765 đang bận/không dùng được; tự chuyển sang '+str(port)+'.')
        log.say('[4/5] Khởi động bộ xử lý...');session=ServerSession(exe,ROOT,log);session.start(port)
        log.say('[5/5] ĐÃ SẴN SÀNG: '+url)
        if args.smoke_test:log.say('Kiểm tra khởi động thành công. Dừng phiên kiểm tra.');return 0
        if not args.no_browser:
            try:
                if not open_app(url,ROOT,log):log.say('Trình duyệt chưa tự mở được. Bạn có thể dán địa chỉ phía trên vào Chrome/Edge.')
            except Exception:log.say('Trình duyệt chưa tự mở được. Bạn có thể dán địa chỉ phía trên vào Chrome/Edge.')
        if os.environ.get('REVOICE_DESKTOP_LAUNCHER')=='1':log.say('Bộ xử lý đang chạy. Thu nhỏ cửa sổ tiến trình khi làm việc; Đóng phần mềm để dừng.')
        else:log.say('Giữ cửa sổ này mở khi sử dụng. Ctrl+C để dừng.\nLỗi khởi động: logs/khoi_dong.log | Lỗi cài đặt: logs/cai_dat.log')
        code=session.process.wait()
        if code == RESTART_CODE:
            return RESTART_CODE
        if code:raise RuntimeError('Bộ xử lý dừng với mã '+str(code)+'. Xem logs/khoi_dong.log.')
        return 0
    except KeyboardInterrupt:log.say('\nĐã dừng theo yêu cầu.');return 0
    except Exception as e:
        log.say('\nKHỞI ĐỘNG CHƯA THÀNH CÔNG: '+str(e));log.say(traceback.format_exc())
        log.say('Gửi file logs/khoi_dong.log để xác định lỗi. Không cần xóa dữ liệu/model hoặc cài lại toàn bộ ngay.');return 1
    finally:
        if session:session.stop()
        log.close()

def main(argv=None):
    with portable_environment(ROOT):return _main(argv)

if __name__=='__main__':raise SystemExit(main())
