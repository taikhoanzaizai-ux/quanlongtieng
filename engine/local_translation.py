"""Multilingual CPU translation using published Argos/CTranslate2 weights."""
import json,re,os
from model_assets import ensure_translation,translation_route
class TranslationModel:
    def __init__(self,source,target,report=print):
        try:import ctranslate2,sentencepiece
        except (ImportError,OSError) as exc:raise RuntimeError('Thư viện dịch local chưa nạp được. Chạy CAP_NHAT_THU_VIEN.bat; nếu báo DLL trên Windows, cần Visual C++ Runtime x64. Chi tiết: '+str(exc)) from exc
        path=ensure_translation(report=report,source=source,target=target)
        self.tokenizer=sentencepiece.SentencePieceProcessor(model_proto=(path/'sentencepiece.model').read_bytes())
        # Native Windows file APIs can fail for a Vietnamese extraction folder.
        # Python reads Unicode paths; the supported files API loads the same model in memory.
        files={f.name:f.read_bytes() for f in (path/'model').iterdir() if f.is_file()} if os.name=='nt' else None
        try:
            supported=ctranslate2.get_supported_compute_types('cpu')
            compute='int8' if 'int8' in supported else 'float32'
            self.engine=ctranslate2.Translator(str(path/'model'),files=files,device='cpu',compute_type=compute,inter_threads=1,intra_threads=2)
        except (ImportError,OSError) as exc:
            raise RuntimeError('Không nạp được thư viện dịch trên máy. Bấm Kiểm tra bộ dịch để xem chi tiết; Windows cần Visual C++ Runtime x64. '+str(exc)) from exc
        self.meta=json.loads((path/'metadata.json').read_text(encoding='utf-8'))
    def translate(self,text):
        # Sentence boundaries keep long captions below the model's sequence limit.
        pieces=re.split(r'(?<=[.!?])\s+|\n+',text.strip());parts=[]
        for piece in pieces:
            tokens=self.tokenizer.encode(piece,out_type=str)
            for start in range(0,len(tokens),200):
                source=tokens[start:start+200];prefix=self.meta.get('target_prefix','')
                target_prefix=[[prefix]] if prefix else None
                result=self.engine.translate_batch([source],target_prefix=target_prefix,beam_size=4,max_decoding_length=512)[0]
                output=result.hypotheses[0]
                if target_prefix:output=output[len(target_prefix[0]):]
                translated=re.sub(r'\s+',' ',self.tokenizer.decode(output).replace('▁',' ')).strip()
                if not translated:raise RuntimeError('Model trả câu dịch rỗng.')
                parts.append(translated)
        return ' '.join(parts)

class MultilingualTranslator:
    def __init__(self,source,target,report=print):
        route=translation_route(source,target)
        if len(route)>1:report(f'Dịch {source} → tiếng Anh → {target}; bước trung gian có thể làm giảm độ chính xác.')
        self.models=[TranslationModel(p['from_code'],p['to_code'],report) for p in route]
    def translate(self,text):
        for model in self.models:text=model.translate(text)
        return text

class EnglishVietnamese(MultilingualTranslator):
    def __init__(self,report=print):super().__init__('en','vi',report)
