import librosa, numpy as np, json, sys, random
from scipy.signal import find_peaks
def analyze(path, sid, holds):
    y,sr=librosa.load(path,sr=22050,mono=True); dur=len(y)/sr; hop=256; fr=sr/hop
    S=np.abs(librosa.stft(y,n_fft=1024,hop_length=hop))**2
    mel=librosa.feature.melspectrogram(S=S,sr=sr,n_mels=64); L=np.log1p(mel*1e2)
    fq=librosa.mel_frequencies(64,fmax=sr/2)
    bands={'low':(fq<180),'mid':(fq>=180)&(fq<2200),'high':(fq>=2200)}
    ev=[]
    for b,m in bands.items():
        f=np.maximum(0,np.diff(L[m],axis=1)).sum(0); f=np.concatenate([[0],f]); f=f/ (np.percentile(f,99)+1e-9)
        sm=np.convolve(f,np.ones(2)/2,'same')
        pk,_=find_peaks(sm,height=0.22 if b!='high' else 0.3,distance=int(0.09*fr),prominence=0.08)
        for p in pk: ev.append((p/fr-0.006,b,float(sm[p])))
    ev.sort()
    # merge near-duplicates across bands (<35ms) -> keep strongest, allow chord flag
    merged=[]
    for t,b,s in ev:
        if merged and t-merged[-1]['t']<0.035:
            m=merged[-1]; m['bands'].append(b); 
            if s>m['s']: m['s']=s
        else: merged.append({'t':t,'bands':[b],'s':s})
    # sections
    mf=librosa.feature.mfcc(S=librosa.power_to_db(mel),n_mfcc=13); rms=librosa.feature.rms(S=S**.5,frame_length=1024)[0]
    feat=np.vstack([librosa.util.normalize(mf,axis=1),librosa.util.normalize(rms)[None]*2])
    k=max(5,int(dur/18)); bnd=librosa.segment.agglomerative(feat,k); bt=sorted(set(float(x/fr) for x in bnd))
    lowt=[e['t'] for e in merged if 'low' in e['bands'] and e['s']>.5]
    cps=[0.0]
    for t in bt[1:]:
        if t-cps[-1]<14 or dur-t<10: continue
        c=min(lowt,key=lambda x:abs(x-t)) if lowt else t
        if abs(c-t)<1.2: t=c
        cps.append(round(t,3))
    # drops: biggest smoothed energy jumps
    r=np.convolve(rms,np.ones(int(fr*.5))/int(fr*.5),'same'); w=int(fr*2)
    jump=np.array([r[i:i+w].mean()-r[max(0,i-w):i].mean() if i>=w else 0 for i in range(len(r)-w)])
    dp,_=find_peaks(jump,height=jump.max()*.35,distance=int(fr*8))
    drops=[round(float(p/fr),2) for p in dp]
    # tempo
    oenv=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop); tempo=float(np.atleast_1d(librosa.beat.beat_track(onset_envelope=oenv,sr=sr,hop_length=hop)[0])[0])
    charts={}
    rnd=random.Random(hash(sid)&0xffff)
    tiers={'easy':(.5,.55,2),'normal':(.27,.35,3),'hard':(.15,.22,4)}
    # first musical start: ignore events in first silence
    for name,(gap,thr,maxchord) in tiers.items():
        notes=[];lastt=-9;last=1;rep=0
        for e in merged:
            if e['s']<thr: continue
            if e['t']-lastt<gap: continue
            bs=e['bands']; 
            base={'low':[0,1],'mid':[1,2],'high':[2,3]}[bs[0]]
            lane=base[0] if (rnd.random()<.5) else base[1]
            if lane==last and rep>=1: lane=base[1] if lane==base[0] else base[0]
            if lane==last: rep+=1
            else: rep=0
            lanes=[lane]
            if name=='hard' and len(set(bs))>1 and e['s']>.8 and len(notes)%3==0:
                l2=[x for x in range(4) if x!=lane and abs(x-lane)>1] or [x for x in range(4) if x!=lane]
                lanes.append(rnd.choice(l2))
            for ln in lanes: notes.append({'t':round(e['t'],3),'l':ln})
            last=lane; lastt=e['t']
        # holds (only if enabled and not easy)
        if holds and name!='easy':
            for i,n in enumerate(notes[:-1]):
                nxt=notes[i+1]['t']-n['t']
                if nxt>0.7 and rnd.random()<.45 and 'len' not in n: n['len']=round(min(nxt-.18,1.6),3)
        charts[name]=notes
    out={'id':sid,'dur':round(dur,3),'bpm':round(tempo,1),'checkpoints':cps,'drops':drops,'charts':charts}
    print(sid,'dur',round(dur,1),'bpm',round(tempo,1),'cps',cps,'drops',drops,{k:len(v) for k,v in charts.items()})
    return out
res={'onsight':analyze('/mnt/user-data/uploads/9fa7f410-On_Sight.mp3','onsight',False),'bskin':analyze('/mnt/user-data/uploads/c689db38-Black_Skinhead.mp3','bskin',True)}
json.dump(res,open('/home/claude/mountain/charts.json','w'),separators=(',',':'))
open('/home/claude/mountain/js/charts.js','w').write('const CHARTS='+json.dumps(res,separators=(',',':'))+';')
