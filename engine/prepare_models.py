"""One-file launcher prepares all translation/diarization model data automatically."""
import json,sys
from pathlib import Path
from revoice_paths import configure
ROOT=Path(__file__).resolve().parent.parent
configure(ROOT)

def prepare(report=print):
    from model_assets import ensure_speakers
    report('Chuẩn bị mô hình phân biệt người nói (ONNX, không cần HF token)…')
    ensure_speakers(report=report)
    from speaker_worker import make_diarizer
    diarizer=make_diarizer(0);del diarizer
    report('Chuẩn bị bộ dịch đa ngôn ngữ · model ban đầu en → vi; các model khác tự tải khi chọn cặp dịch…')
    from local_translation import EnglishVietnamese
    translator=EnglishVietnamese(report=report);del translator
    report('Chuẩn bị mô hình phân loại giọng Nam/Nữ…')
    from voice_gender import VoiceGenderClassifier
    classifier=VoiceGenderClassifier();del classifier
    result={'ready':True,'speakers':'sherpa-onnx','translation':'en-vi','gender':True}
    (ROOT/'models/ready-2.4.json').write_text(json.dumps(result),encoding='utf-8')
    report('Đã nạp kiểm tra xong các mô hình. Lần sau dùng lại dữ liệu đã tải.')
    return result
if __name__=='__main__':
    try:prepare(lambda text:print(text,flush=True))
    except Exception as e:print('Chưa chuẩn bị xong model: '+str(e),flush=True);raise
