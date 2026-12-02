"""Local ONNX diarization; public publisher models, no account/token required."""
import sys,json,wave
from pathlib import Path
from revoice_paths import configure
ROOT=Path(__file__).resolve().parent.parent
configure(ROOT)

def make_diarizer(count=0):
    import sherpa_onnx
    from model_assets import ensure_speakers
    seg,emb=ensure_speakers(report=lambda text:print(text,flush=True))
    config=sherpa_onnx.OfflineSpeakerDiarizationConfig(
        segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(model=str(seg),window_shift_ratio=.1),num_threads=2,provider='cpu'),
        embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=str(emb),num_threads=2,provider='cpu'),
        clustering=sherpa_onnx.FastClusteringConfig(num_clusters=count if count else -1,threshold=.5),min_duration_on=.3,min_duration_off=.5)
    if not config.validate():raise RuntimeError('Model người nói chưa sẵn sàng. Mở lại phần mềm để tự chuẩn bị model.')
    return sherpa_onnx.OfflineSpeakerDiarization(config)

def embeddings(samples,turns):
    import numpy as np,sherpa_onnx
    from model_assets import ensure_speakers
    from speaker_groups import vector
    _,path=ensure_speakers(report=lambda text:print(text,flush=True))
    extractor=sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=str(path),num_threads=2,provider='cpu'))
    result={}
    for name in dict.fromkeys(t['speaker'] for t in turns):
        spans=sorted((t for t in turns if t['speaker']==name),key=lambda t:t['end']-t['start'],reverse=True)
        # Sample strong turns throughout the recording, rather than just the first replies.
        if len(spans)>12:spans=[spans[i] for i in np.linspace(0,len(spans)-1,12,dtype=int)]
        features=[]
        for t in spans:
            part=samples[max(0,int(t['start']*16000)):min(len(samples),int(min(t['end'],t['start']+6)*16000))]
            if len(part)<8000:continue
            stream=extractor.create_stream();stream.accept_waveform(16000,part);stream.input_finished()
            if extractor.is_ready(stream):
                v=vector(extractor.compute(stream))
                if v is not None:features.append(v)
        # A medoid rejects occasional contaminated/overlapped excerpts before averaging.
        if len(features)>2:
            scores=np.asarray(features)@np.asarray(features).T;medoid=int(np.argmax(np.median(scores,axis=1)))
            features=[v for v,score in zip(features,scores[medoid]) if score>=.5]
        v=vector(np.mean(features,axis=0)) if features else None
        result[name]=v.tolist() if v is not None else []
    return result

def analyze(samples,count=0,auto_gender=True):
    from speaker_groups import limit_groups,consolidate_identities
    # Detect natural acoustic identities first; apply the user limit AFTER category inference.
    pipeline=make_diarizer(0)
    turns=[{'start':round(t.start,3),'end':round(t.end,3),'speaker':'RAW_'+str(t.speaker)} for t in pipeline.process(samples).sort_by_start_time()]
    del pipeline
    features=embeddings(samples,turns);genders={};warnings=[]
    if auto_gender:
        try:
            from voice_gender import VoiceGenderClassifier,voice_windows
            classifier=VoiceGenderClassifier()
            for name in features:genders[name]=classifier.classify(voice_windows(samples,16000,turns,name))
        except Exception as e:warnings.append('Chưa phân loại được Nam/Nữ; không tự chọn preset trái nhóm. '+str(e)[:350])
    profiles=[{'id':name,'embedding':feature,'gender':genders.get(name,{}).get('gender','unknown'),'gender_confidence':genders.get(name,{}).get('confidence')} for name,feature in features.items()]
    raw_count=len(features)
    turns,profiles=consolidate_identities(turns,profiles)
    identity_count=len(profiles)
    if identity_count<raw_count:warnings.append(f'Đã đối chiếu toàn bộ lượt nói: gom {raw_count} cụm âm thanh về {identity_count} người nói tương tự, kể cả các lượt nói cách xa nhau.')
    turns,profiles=limit_groups(turns,profiles,count)
    if count and identity_count>count:warnings.append(f'Đã gộp {identity_count} người nói thành {len(profiles)} nhóm lồng tiếng theo số bạn chọn, ưu tiên đặc trưng giọng và giữ riêng Nam/Nữ.')
    if count and identity_count<count:warnings.append(f'Chỉ tìm thấy {identity_count} người nói sau đối chiếu; dùng {identity_count}/{count} nhóm, không tạo người nói giả.')
    return {'turns':turns,'profiles':profiles,'genders':{p['id']:{'gender':p['gender'],'confidence':p['gender_confidence']} for p in profiles},'detected_count':identity_count,'raw_cluster_count':raw_count,'requested_count':count,'warnings':warnings}

def main():
    import numpy as np
    req=json.load(sys.stdin)
    with wave.open(req['wav']) as f:
        if f.getsampwidth()!=2 or f.getnchannels()!=1 or f.getframerate()!=16000:raise ValueError('Expected mono PCM16 16000 Hz')
        samples=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype('float32')/32768
    result=analyze(samples,req.get('num_speakers',0),req.get('auto_gender',True))
    print('QUAN_SPEAKERS='+json.dumps(result),flush=True)
if __name__=='__main__':main()
