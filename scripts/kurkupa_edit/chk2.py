import cv2,numpy as np,subprocess,soundfile as sf,sys
c=cv2.VideoCapture('kurkupa_v2.mp4');p=None;d=[]
while 1:
    ok,f=c.read()
    if not ok: break
    g=cv2.resize(cv2.cvtColor(f[420:1500],6),(180,180)).astype(int); d.append(0 if p is None else abs(g-p).mean()); p=g
sys.argv=['x','x']; import comp2 as K
print('frames',len(d)); print('cuts',[ '%.2f:%+.0fms'%(a,(int(np.argmax(d[int(round(a*60))-6:int(round(a*60))+7]))-6)*1000/60) for a,_ in K.T])
subprocess.run('ffmpeg -v error -y -i kurkupa_v2.mp4 o.wav',shell=True); a,sr=sf.read('o.wav'); n,_=sf.read('n.wav',always_2d=True); s=int(K.TD*sr); m=n[int(K.SD*sr):]; L=min(len(a)-s,len(m)); x=a[s:s+L,0];y=m[:L,0]
best=max((np.corrcoef(x[2000:L-2000],y[2000+q:L-2000+q])[0,1],q) for q in range(-600,601,20)); print('music corr %.4f lag %.1fms peak %.2f'%(best[0],best[1]/sr*1000,abs(a).max()))
