import librosa,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
y,sr=librosa.load('/mnt/user-data/uploads/9fa7f410-On_Sight.mp3',sr=22050)
M=librosa.power_to_db(librosa.feature.melspectrogram(y=y,sr=sr,n_mels=128,fmax=8000),ref=np.max)
fig,ax=plt.subplots(2,1,figsize=(16,8))
for a,(t0,t1) in zip(ax,((70,100),(125,156.5))):
    i0,i1=int(t0*sr/512),int(t1*sr/512);a.imshow(M[:,i0:i1],aspect='auto',origin='lower',extent=[t0,t1,0,8000],cmap='magma');a.set_xticks(range(t0,int(t1)+1,2))
plt.tight_layout();plt.savefig('spec.png',dpi=70)
# tonality: chroma peakiness
ch=librosa.feature.chroma_cqt(y=librosa.effects.harmonic(y),sr=sr,hop_length=512)
pk=ch.max(0)/(ch.sum(0)+1e-6)
fr=librosa.frames_to_time(np.arange(ch.shape[1]),sr=sr,hop_length=512)
for t in range(70,156):
    m=(fr>=t)&(fr<t+1);print(t,'%.2f'%pk[m].mean(),end=' | ')
