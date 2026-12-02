"""Local acoustic voice-category suggestions. Never infer a person's identity."""
import json,os
MODEL='prithivMLmods/Common-Voice-Gender-Detection-ONNX'
REVISION='d26451e1fdf1759ac7d2566d4b25304e72b5614a'

def voice_windows(samples,rate,turns,speaker):
    """Up to three separate speech excerpts, four seconds each; no silence padding."""
    spans=sorted((t for t in turns if t['speaker']==speaker and t['end']-t['start']>=1.5),key=lambda t:t['end']-t['start'],reverse=True)
    result=[]
    for turn in spans[:3]:
        length=min(4,turn['end']-turn['start']);start=turn['start']+(turn['end']-turn['start']-length)/2
        part=samples[max(0,int(start*rate)):min(len(samples),int((start+length)*rate))]
        if len(part)>=int(rate*1.5):result.append(part)
    if not result:
        # Short replies from the same acoustic identity can jointly provide enough speech.
        fragments=[samples[max(0,int(t['start']*rate)):min(len(samples),int(t['end']*rate))] for t in turns if t['speaker']==speaker and t['end']-t['start']>=.25]
        if fragments:
            import numpy as np
            joined=np.concatenate(fragments)[:4*rate]
            if len(joined)>=int(rate*1.5):result.append(joined)
    return result

def summarize(scores,labels,threshold=.85):
    """Disagreement and weak scores remain unknown rather than forcing an assignment."""
    import numpy as np
    if not scores:return {'gender':'unknown','confidence':None}
    scores=np.asarray(scores,dtype=float)
    if scores.ndim!=2 or scores.shape[1]!=len(labels) or not np.isfinite(scores).all():raise ValueError('Kết quả model Nam/Nữ không hợp lệ.')
    means=scores.mean(axis=0);index=int(means.argmax());label=labels[index];score=float(means[index])
    accepted=label in ('male','female') and score>=threshold and all(int(row.argmax())==index for row in scores)
    return {'gender':label if accepted else 'unknown','confidence':round(score,4)}

class VoiceGenderClassifier:
    def __init__(self):
        os.environ['ORT_DISABLE_TELEMETRY']='1'
        os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
        import onnxruntime as ort
        ort.disable_telemetry_events()
        from huggingface_hub import hf_hub_download
        # Only data/ONNX weights are downloaded, no remote Python code is executed.
        def cached(name):
            try:return hf_hub_download(MODEL,name,revision=REVISION,token=False,local_files_only=True)
            except (OSError,RuntimeError):return hf_hub_download(MODEL,name,revision=REVISION,token=False)
        config=cached('config.json')
        with open(config,encoding='utf-8') as f:labels=json.load(f)['id2label']
        self.labels=[labels[str(i)].lower() for i in range(len(labels))]
        if set(self.labels)!={'male','female'}:raise ValueError('Model không có đúng nhãn male/female.')
        model=cached('onnx/model_quantized.onnx')
        options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
        self.session=ort.InferenceSession(model,sess_options=options,providers=['CPUExecutionProvider'])
    def classify(self,windows,rate=16000):
        import numpy as np
        if rate!=16000:raise ValueError('Phân loại giọng cần âm thanh mono 16000 Hz.')
        scores=[]
        for part in windows:
            x=np.asarray(part,dtype=np.float32)
            if len(x)<24000 or not np.isfinite(x).all() or float(np.sqrt(np.mean(x*x)))<.0005:continue
            x=(x-x.mean())/np.sqrt(x.var()+1e-7);x=x[None,:].astype(np.float32)
            inputs={}
            for item in self.session.get_inputs():
                if item.name=='input_values':inputs[item.name]=x
                elif item.name=='attention_mask':inputs[item.name]=np.ones(x.shape,dtype=np.int64)
                else:raise ValueError('Input ONNX chưa được hỗ trợ: '+item.name)
            logits=np.asarray(self.session.run(None,inputs)[0])[0]
            probs=np.exp(logits-logits.max());probs/=probs.sum();scores.append(probs)
        return summarize(scores,self.labels)
