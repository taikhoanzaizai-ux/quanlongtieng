"""Keep all app-managed writable files beside the extracted application."""
from pathlib import Path
import os,sys,tempfile

def configure(root,activate=True):
    root=Path(root).resolve()
    locations={
        'TEMP':root/'runtime/tmp','TMP':root/'runtime/tmp','TMPDIR':root/'runtime/tmp',
        'PIP_CACHE_DIR':root/'runtime/cache/pip','XDG_CACHE_HOME':root/'runtime/cache',
        'APPDATA':root/'runtime/appdata','LOCALAPPDATA':root/'runtime/localappdata',
        'HF_HOME':root/'models/huggingface','HF_HUB_CACHE':root/'models/huggingface/hub',
        'HUGGINGFACE_HUB_CACHE':root/'models/huggingface/hub','HF_ASSETS_CACHE':root/'models/huggingface/assets',
        'HF_DATASETS_CACHE':root/'models/huggingface/datasets','TRANSFORMERS_CACHE':root/'models/huggingface/hub',
        'TORCH_HOME':root/'models/torch','NUMBA_CACHE_DIR':root/'runtime/cache/numba',
        'MPLCONFIGDIR':root/'runtime/cache/matplotlib','PYTHONPYCACHEPREFIX':root/'runtime/pycache',
        'OLLAMA_MODELS':root/'models/ollama',
    }
    for name,path in locations.items():
        path.mkdir(parents=True,exist_ok=True)
        if activate:os.environ[name]=str(path)
    privacy={'ORT_DISABLE_TELEMETRY':'1','HF_HUB_DISABLE_TELEMETRY':'1'}
    if activate:os.environ.update(privacy)
    for folder in ('data','logs','tools','exports'): (root/folder).mkdir(exist_ok=True)
    if activate:
        tempfile.tempdir=str(locations['TEMP']);sys.pycache_prefix=str(locations['PYTHONPYCACHEPREFIX']);os.environ['PIP_USER']='0'
    return {**{name:str(path) for name,path in locations.items()},**privacy,'PIP_USER':'0'}

from contextlib import contextmanager
@contextmanager
def portable_environment(root):
    paths=configure(root,activate=False);previous={name:os.environ.get(name) for name in paths};old_temp=tempfile.tempdir;old_prefix=sys.pycache_prefix
    try:
        configure(root);yield paths
    finally:
        for name,value in previous.items():
            if value is None:os.environ.pop(name,None)
            else:os.environ[name]=value
        tempfile.tempdir=old_temp;sys.pycache_prefix=old_prefix


def hidden_process():
    """Console tools keep their captured logs without flashing a console on Windows."""
    return {'creationflags':0x08000000} if os.name=='nt' else {}
