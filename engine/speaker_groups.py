"""Acoustic group limits and stable IDs; never merge two confident opposite voice categories."""
import numpy as np

def vector(value):
    a=np.asarray(value,dtype=np.float32)
    if a.ndim!=1 or not a.size or not np.isfinite(a).all() or np.linalg.norm(a)<1e-8:return None
    return a/np.linalg.norm(a)

def similarity(a,b):
    a,b=vector(a),vector(b)
    return float(a@b) if a is not None and b is not None and a.shape==b.shape else -1.

def gender_of(profile):
    label=profile.get('gender','unknown')
    return label if label in ('male','female') else 'unknown'

def limit_groups(turns,profiles,count):
    """Keep every turn/time; repeatedly merge nearest compatible acoustic centroids."""
    if not 0<=count<=64:raise ValueError('Số người nói cần từ 0 đến 64.')
    live=list(dict.fromkeys(t['speaker'] for t in turns));lookup={p['id']:p for p in profiles}
    durations={name:sum(t['end']-t['start'] for t in turns if t['speaker']==name) for name in live}
    groups=[]
    for name in live:
        p=lookup.get(name,{});v=vector(p.get('embedding',[]));label=gender_of(p)
        groups.append({'members':[name],'embedding':v,'weight':max(.01,durations[name]),'labels':{label} if label!='unknown' else set(),'confidence':p.get('gender_confidence')})
    requested=count or len(groups)
    while len(groups)>requested:
        candidates=[]
        for i,a in enumerate(groups):
            for j in range(i+1,len(groups)):
                b=groups[j]
                if len(a['labels']|b['labels'])>1:continue
                score=similarity(a['embedding'] if a['embedding'] is not None else [],b['embedding'] if b['embedding'] is not None else [])
                candidates.append((score,i,j))
        if not candidates:raise ValueError('Số nhóm quá ít để giữ riêng giọng Nam và Nữ. Chọn ít nhất 2 người nói.')
        score,i,j=max(candidates,key=lambda c:(c[0],-c[1],-c[2]));a,b=groups[i],groups[j]
        if score<=-1:raise ValueError('Chưa đủ đặc trưng âm thanh để gộp đúng số người. Thử đoạn có lời rõ hơn.')
        combined=vector(a['embedding']*a['weight']+b['embedding']*b['weight'])
        confidence=[v for v in (a['confidence'],b['confidence']) if v is not None]
        groups[i]={'members':a['members']+b['members'],'embedding':combined,'weight':a['weight']+b['weight'],'labels':a['labels']|b['labels'],'confidence':min(confidence) if confidence else None};groups.pop(j)
    mapping={};result=[]
    # Keep first-appearance order deterministic; original times are untouched.
    groups.sort(key=lambda g:min(live.index(n) for n in g['members']))
    for i,g in enumerate(groups):
        name=f'SPEAKER_{i}'
        for member in g['members']:mapping[member]=name
        result.append({'id':name,'embedding':g['embedding'].tolist() if g['embedding'] is not None else [],'gender':next(iter(g['labels'])) if g['labels'] else 'unknown','gender_confidence':g['confidence'],'source_count':sum(lookup.get(n,{}).get('source_count',1) for n in g['members'])})
    return [{**t,'speaker':mapping[t['speaker']]} for t in turns],result

def consolidate_identities(turns,profiles,threshold=.55):
    """Join fragmented acoustic identities across the WHOLE recording, independent of count.

    Complete-link evidence prevents A~B~C chains joining A to dissimilar C.
    Simultaneous voices and confidently opposite categories cannot be one speaker.
    Invalid/missing features stay separate rather than using turn order or text.
    """
    live=list(dict.fromkeys(t['speaker'] for t in turns));lookup={p['id']:p for p in profiles}
    groups=[[name] for name in live]
    # Precompute evidence once; repeated merges must not rescan long recordings.
    conflicts=set();active=[]
    for turn in sorted(turns,key=lambda t:t['start']):
        active=[t for t in active if t['end']>turn['start']+.15]
        for other in active:
            if other['speaker']!=turn['speaker'] and min(other['end'],turn['end'])-turn['start']>.15:conflicts.add(frozenset((other['speaker'],turn['speaker'])))
        active.append(turn)
    scores={}
    for i,x in enumerate(live):
        for y in live[i+1:]:
            px,py=lookup.get(x,{}),lookup.get(y,{})
            labels={gender_of(px),gender_of(py)}-{'unknown'}
            scores[frozenset((x,y))]=-1. if len(labels)>1 or frozenset((x,y)) in conflicts else similarity(px.get('embedding',[]),py.get('embedding',[]))
    while True:
        best=None
        for i,a in enumerate(groups):
            for j in range(i+1,len(groups)):
                b=groups[j]
                score=min(scores[frozenset((x,y))] for x in a for y in b)
                if score>=threshold and (best is None or score>best[0]):best=(score,i,j)
        if best is None:break
        _,i,j=best;groups[i]+=groups.pop(j)
    mapping={};out=[]
    for members in groups:
        name=members[0];parts=[];labels=set();conf=[]
        for member in members:
            mapping[member]=name;p=lookup.get(member,{})
            v=vector(p.get('embedding',[]))
            weight=sum(max(0,t['end']-t['start']) for t in turns if t['speaker']==member)
            if v is not None:parts.append((v,max(.01,weight)))
            label=gender_of(p)
            if label!='unknown':
                labels.add(label)
                if p.get('gender_confidence') is not None:conf.append(p['gender_confidence'])
        v=vector(sum((v*w for v,w in parts),np.zeros_like(parts[0][0]))) if parts else None
        out.append({**lookup.get(name,{}),'id':name,'embedding':v.tolist() if v is not None else [],'gender':next(iter(labels)) if labels else 'unknown','gender_confidence':min(conf) if conf else None,'source_count':sum(lookup.get(n,{}).get('source_count',1) for n in members)})
    return [{**t,'speaker':mapping[t['speaker']]} for t in turns],out

def stable_profiles(turns,profiles,previous,threshold=.65):
    """Match by sound, with one-to-one IDs and a hard veto on opposite known categories."""
    scores=[]
    for i,p in enumerate(profiles):
        for old in previous:
            if gender_of(p)!='unknown' and gender_of(old)!='unknown' and gender_of(p)!=gender_of(old):continue
            score=similarity(p.get('embedding',[]),old.get('embedding',[]))
            if score>=threshold:scores.append((score,i,old['id']))
    matches={};used=set()
    for score,i,old in sorted(scores,reverse=True):
        if i not in matches and old not in used:matches[i]=old;used.add(old)
    reserved={p['id'] for p in previous};mapping={};out=[]
    for i,p in enumerate(profiles):
        name=matches.get(i)
        if name is None:
            serial=0
            while f'SPEAKER_{serial}' in reserved or f'SPEAKER_{serial}' in used:serial+=1
            name=f'SPEAKER_{serial}';used.add(name)
        mapping[p['id']]=name;out.append({**p,'id':name})
    return [{**t,'speaker':mapping[t['speaker']]} for t in turns],out
