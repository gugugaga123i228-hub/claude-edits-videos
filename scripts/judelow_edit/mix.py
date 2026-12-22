import numpy as np,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt
SR=44100; P=.36595; D=11.53; TE=D+28*P; DUR=TE+3.6; N=int(DUR*SR)
def rd(f,ss,t): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(t),'-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
m=rd('s/song.mp4',0,80); v=rd('s/i500.mp4',381.5+1.17,13.0)
print('voice rms',np.sqrt((v[:int(10*SR)]**2).mean()),'song',np.sqrt((m[30*SR:34*SR]**2).mean()))
o=np.zeros((N,2),np.float32); t=np.arange(N)/SR
a=int((36.308-D)*SR); d=int(D*SR); mi=m[a:a+d].copy()
lp=sosfilt(butter(2,900,fs=SR,output='sos'),mi,axis=0)
x=t[:d]; g=np.interp(x,[0,7.2,9.6,10.9,11.0,D],[.16,.20,.34,.42,.55,.6]); wet=np.interp(x,[0,7.2,10.8,11],[.75,.6,.1,0])
o[:d]+=((lp*wet[:,None]*1.2+mi*(1-wet[:,None]))*g[:,None])
nv=v[:d+int(.9*SR)]; e=np.ones(len(nv)); e[:900]=np.linspace(0,1,900); q=int(.9*SR); e[-q:]=np.linspace(1,0,q)**2*.5
vr=np.sqrt((v[:int(10*SR)]**2).mean()); o[:len(nv)]+=np.tanh(nv*e[:,None]*(.20/vr)*1.0)*.95
b=int(59.944*SR); n=int(29*P*SR); dr=m[b:b+n]; o[d:d+n]+=dr*.92
# ending: loop beats 24-28 through a closing low-pass
c=int((59.944+24*P)*SR); bar=m[c:c+int(4*P*SR)]; s=int(TE*SR); L=N-s; tl=np.tile(bar,(int(np.ceil(L/len(bar))),1))[:L]
o[s:s+L]=0 if False else o[s:s+L]
o[s:N]=0; out=np.zeros_like(tl); B=2048; w=np.hanning(B*2)[:,None]
Fz=lambda q:9000*(.028**min(1,q/2.6))
for k in range(-B,L,B):
    i0,i1=max(0,k),min(L,k+2*B); seg=tl[max(0,i0-4096):i1]; y=sosfilt(butter(2,min(16000,max(180,Fz(i0/SR))),fs=SR,output='sos'),seg,axis=0)[-(i1-i0):]; out[i0:i1]+=y*w[i0-k:i1-k]
u=np.arange(L)/SR; o[s:N]=out*(np.cos(np.clip(u/3.4,0,1)*np.pi/2)**1.6)[:,None]*.92
f=60; o[s-f:s]*=np.linspace(1,.9,f)[:,None]
pk=np.abs(o).max(); o=np.tanh(o*1.15)/np.tanh(max(1,pk*1.15))*.97
sf.write('mix.wav',o,SR); print([round(float(np.sqrt((o[int(i*SR/2):int((i+1)*SR/2)]**2).mean())),2) for i in range(int(DUR*2))])
