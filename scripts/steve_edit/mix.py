import numpy as np,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100; P=.375; DROP=109.315; VS=105.40; VE=DROP-7*P; RI=5; NB=32; D=round(VE-VS+RI*P,4); TE=D+NB*P; DUR=TE+3.4; N=int(DUR*SR)
def rd(f,ss,t,r=SR): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(t),'-i',f,'-ac','2','-ar',str(r),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
if __name__=='__main__':
    # where the words are: vocal band of the original vs the remix
    a=rd('s/song.mp4',126,5,8000).mean(1); b=rd('s/mad.mp4',98,14,8000).mean(1); s=butter(4,[500,3000],'band',fs=8000,output='sos'); a,b=sosfilt(s,a),sosfilt(s,b)
    c=np.abs(fftconvolve(b,a[::-1],'valid')); k=c.argmax(); print('orig 126.0 = remix %.3f'%(98+k/8000),'peak/median %.1f'%(c[k]/np.median(c)))
    e=rd('s/mad.mp4',104,6).mean(1); print([(round(104+i*.125,2),round(float(np.sqrt((e[int(i*.125*SR):int((i+1)*.125*SR)]**2).mean())),2)) for i in range(48)])
    m=rd('s/mad.mp4',0,140); n=int(TE*SR); o=np.zeros((N,2),np.float32); r0=int((DROP-RI*P)*SR); nv=int(SR*(D-RI*P)); nv=n-(n-nv); o[nv:n]=m[r0:r0+n-nv]; q=int(RI*P*SR); o[nv:nv+q]*=np.interp(np.arange(q)/SR,[0,3.2*P,RI*P-.06,RI*P],[1.7,1.7,1.0,1.0])[:,None]; x=int(.02*SR); v=m[int(VS*SR):int(VS*SR)+nv+x].copy(); v[:x]*=np.linspace(0,1,x)[:,None]; v[-x:]*=np.linspace(1,0,x)[:,None]; o[nv:nv+x]*=np.linspace(0,1,x)[:,None]; o[:nv+x]+=v*1.15
    bs=int((DROP+16*P)*SR); bar=m[bs:bs+int(8*P*SR)]; L=N-n; tl=np.tile(bar,(int(np.ceil(L/len(bar))),1))[:L]; out=np.zeros_like(tl); B=2048; w=np.hanning(B*2)[:,None]
    for k in range(-B,L,B):
        i0,i1=max(0,k),min(L,k+2*B); x=tl[max(0,i0-4096):i1]; y=sosfilt(butter(2,min(16000,max(160,9000*(.02**min(1,i0/SR/2.5)))),fs=SR,output='sos'),x,axis=0)[-(i1-i0):]; out[i0:i1]+=y*w[i0-k:i1-k]
    u=np.arange(L)/SR; o[n:]=out*(np.cos(np.clip(u/3.2,0,1)*np.pi/2)**1.6)[:,None]
    o=np.tanh(o*1.05)/np.tanh(1.05*max(1,np.abs(o).max()))*.97; sf.write('mix.wav',o,SR); print('dur',DUR,'D',D,'TE',TE)
