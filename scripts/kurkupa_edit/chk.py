import cv2,numpy as np,subprocess,soundfile as sf
c=cv2.VideoCapture('kurkupa_v1.mp4'); p=None; d=[];sh=[]
while 1:
    r,f=c.read()
    if not r: break
    g=cv2.resize(cv2.cvtColor(f,6),(180,180)).astype(int); d.append(0 if p is None else abs(g-p).mean()); p=g
print('frames',len(d),'frozen',sum(x<.02 for x in d[10:1330]))
import sys; sys.argv=['x','x']; import comp
for a,_ in comp.T[1:]:
    k=int(round(a*60)); w=d[k-8:k+12]; print('%.2f:%+.0fms'%(a,(np.argmax(w)-8)*1000/60),end='  ')
subprocess.run('ffmpeg -v error -y -i kurkupa_v1.mp4 o.wav',shell=True)
a,sr=sf.read('o.wav'); b,s2=sf.read('mix.wav'); n=min(len(a),len(b)); print('\ncorr',np.corrcoef(a[:n,0],b[:n,0])[0,1],'peak',abs(a).max(),'rms',a[:int(11*sr)].std())
