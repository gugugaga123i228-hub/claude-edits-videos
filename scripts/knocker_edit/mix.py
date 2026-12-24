import numpy as np,soundfile as sf,scipy.signal as sg
from shots import *
sr=44100; TE=D+21.9*P; DUR=TE+2.6
x,_=sf.read('song.wav',always_2d=True); n=int(DUR*sr); m=x[int(S0*sr):int(S0*sr)+n].copy().astype(float)
t=np.arange(n)/sr; m[:int(.12*sr)]*=np.linspace(0,1,int(.12*sr))[:,None]
i=t<D-.02; m[i]*=2.2          # quiet intro up so it is heard on a phone
# soft end: low-pass closing + fade
a=int((TE)*sr); seg=m[a:]; L=len(seg); lp=sg.sosfilt(sg.butter(2,500,fs=sr,output='sos'),m,axis=0)[a:]; k=np.clip(np.arange(L)/(1.4*sr),0,1)[:,None]; g=(np.clip(1-np.arange(L)/(L*.97),0,1)**1.6)[:,None]; m[a:]=(seg*(1-k)+lp*k)*g
m*=.62
rng=np.random.RandomState(3)
def knock(v,j):
    q=int(.32*sr); u=np.arange(q)/sr; s=0
    for f,d,amp in((92,.055,1.0),(178,.045,.9),(331,.028,.55),(612,.016,.35),(1140,.008,.22)): s=s+amp*np.sin(2*np.pi*f*(1+.012*j)*u+.3)*np.exp(-u/d)
    s+=sg.lfilter(*sg.butter(2,[300/sr*2,2600/sr*2],'band'),rng.randn(q))*np.exp(-u/.006)*1.6
    r=np.zeros(int(.7*sr)); r[:q]=s
    for dl,ga in((.031,.28),(.053,.2),(.089,.13),(.14,.08)): r[int(dl*sr):int(dl*sr)+q]+=s*ga
    return v*r/np.abs(r).max()
for j,kt in enumerate((D-3*P,D-2.5*P,D-2*P)):
    s=knock((.8,.8,.92)[j],j); a=int(kt*sr); m[a:a+len(s)]+=s[:,None]
# creak-free door: short air before the drop is left silent on purpose
sf.write('mix.wav',np.clip(np.tanh(m*1.02),-.97,.97),sr)
