"""Speaker/caption alignment helpers, independent of ML runtime."""
def assign_speakers(captions,turns):
    results=[];ambiguous=0
    def label(start,end):
        scores={}
        for turn in turns:
            overlap=max(0,min(end,turn['end'])-max(start,turn['start']))
            if overlap:scores[turn['speaker']]=scores.get(turn['speaker'],0)+overlap
        return max(scores,key=scores.get) if scores else 'UNASSIGNED'
    for caption in captions:
        words=caption.get('words') or []
        if words:
            groups=[]
            for word in words:
                speaker=label(word['start'],word['end'])
                if groups and groups[-1]['speaker']==speaker:
                    groups[-1]['end']=word['end'];groups[-1]['text']+=word['word']
                else:groups.append({'start':word['start'],'end':word['end'],'text':word['word'],'speaker':speaker})
            results.extend({**g,'text':g['text'].strip()} for g in groups if g['text'].strip() and g['end']>g['start'])
        else:
            seen={t['speaker'] for t in turns if min(caption['end'],t['end'])>max(caption['start'],t['start'])}
            ambiguous+=len(seen)>1
            results.append({**{k:v for k,v in caption.items() if k!='words'},'speaker':label(caption['start'],caption['end'])})
    return results,ambiguous


def recover_speakers(captions,turns):
    """Reassign existing timed lines without losing bilingual text or changing their order."""
    assigned,ambiguous=assign_speakers(captions,turns)
    for line in assigned:
        if line['speaker']!='UNASSIGNED':continue
        # Only repair a small ASR/segmentation timing gap, never guess across silence.
        near=sorted(((max(t['start']-line['end'],line['start']-t['end'],0),t) for t in turns),key=lambda p:p[0])
        if near and near[0][0]<=.5:line['speaker']=near[0][1]['speaker']
    return assigned,ambiguous


def align_speaker_ids(captions,turns,genders=None,profiles=None):
    """Keep a previous character's chosen voice when acoustic cluster IDs change on retry."""
    scores={}
    old_genders={p['id']:p.get('gender','unknown') for p in profiles or []}
    previous={c.get('speaker') for c in captions if c.get('speaker') and c.get('speaker')!='UNASSIGNED'}
    for c in captions:
        if c.get('speaker') not in previous:continue
        for t in turns:
            new_gender=(genders or {}).get(t['speaker'],{}).get('gender','unknown');old_gender=old_genders.get(c.get('speaker'),'unknown')
            if new_gender in ('male','female') and old_gender in ('male','female') and new_gender!=old_gender:continue
            overlap=max(0,min(c['end'],t['end'])-max(c['start'],t['start']))
            key=(t['speaker'],c['speaker']);scores[key]=scores.get(key,0)+overlap
    mapping={};used=set()
    for (cluster,old),overlap in sorted(scores.items(),key=lambda item:item[1],reverse=True):
        if overlap>0 and cluster not in mapping and old not in used:mapping[cluster]=old;used.add(old)
    for t in turns:
        key=t['speaker']
        if key in mapping:continue
        candidate=key
        while candidate in used or candidate in previous:candidate='RETRY_'+candidate
        mapping[key]=candidate;used.add(candidate)
    return [{**t,'speaker':mapping[t['speaker']]} for t in turns],mapping
