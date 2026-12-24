import numpy as np,soundfile as sf,scipy.signal as sg
from shots import *
sr=44100; TE=D+22.7*P; DUR=TE+2.7; x,_=sf.read('song.wav',always_2d=True); n=int(DUR*sr); s0=int(S0*sr); m=x[s0:s0+n].astype(float).copy()
# after the last beat the song swears: play the bar from 16 beats earlier instead, faded and low-passed
a=int((D+22*P)*sr); src=s0+a-int(round(16*P*sr)); alt=x[src:src+n-a].astype(float); w=np.clip(np.arange(n-a)/(.03*sr),0,1)[:,None]; m[a:]=m[a:]*(1-w)+alt*w
e=int(TE*sr); lp=sg.sosfilt(sg.butter(2,450,fs=sr,output='sos'),m,axis=0); L=n-e; k=np.clip(np.arange(L)/(1.3*sr),0,1)[:,None]; g=(np.clip(1-np.arange(L)/(L*.97),0,1)**1.5)[:,None]; m[e:]=(m[e:]*(1-k)+lp[e:]*k)*g
i=np.arange(n)<int((D-.01)*sr); m[i]*=1.15; m[:int(.05*sr)]*=np.linspace(0,1,int(.05*sr))[:,None]
m*=.80; sf.write('mix.wav',np.clip(np.tanh(m*1.02),-.97,.97),sr)
