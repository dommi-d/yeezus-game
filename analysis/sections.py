import librosa,numpy as np,json
y,sr=librosa.load('/mnt/user-data/uploads/9fa7f410-On_Sight.mp3',sr=22050)
hop=512
S=np.abs(librosa.stft(y,n_fft=2048,hop_length=hop))
H,P=librosa.decompose.hpss(S)
rms=librosa.feature.rms(S=S)[0]
hr=np.sqrt((H**2).sum(0));pr=np.sqrt((P**2).sum(0))
cent=librosa.feature.spectral_centroid(S=S,sr=sr)[0]
fr=librosa.frames_to_time(np.arange(len(rms)),sr=sr,hop_length=hop)
def bins(a,w=1.0):
    out=[];t=0
    while t<fr[-1]:
        m=(fr>=t)&(fr<t+w);out.append(a[m].mean() if m.any() else 0);t+=w
    return np.array(out)
R=bins(rms);HR=bins(hr);PR=bins(pr);C=bins(cent)
print('sec  rms   harm  perc  h/p  cent')
for i in range(len(R)):
    if i>=100 or i%4==0: print(i,'%.3f %.1f %.1f %.2f %d'%(R[i],HR[i],PR[i],HR[i]/(PR[i]+1e-6),C[i]))
# segmentation
mf=librosa.feature.mfcc(S=librosa.power_to_db(librosa.feature.melspectrogram(S=S**2,sr=sr)),n_mfcc=13)
ch=librosa.feature.chroma_stft(S=S,sr=sr)
F=np.vstack([librosa.util.normalize(mf,axis=1),ch]);F=librosa.feature.stack_memory(F,n_steps=4,delay=8)
for k in (8,12):
    b=librosa.segment.agglomerative(F,k)
    print(k,[round(float(t),1) for t in librosa.frames_to_time(b,sr=sr,hop_length=hop)])
