import cv2,numpy as np,os,subprocess,sys
from plan import *
os.makedirs('fr',exist_ok=True)
crop={}
def bars(s):
    if s not in crop:
        c=cv2.VideoCapture(s+'.mp4');n=c.get(7);m=np.zeros(1080)
        for k in np.linspace(.1,.85,14): c.set(1,int(n*k));ok,f=c.read(); m=np.maximum(m,f.max(2).mean(1)) if ok else m
        r=np.where(m>12)[0];crop[s]=(r[0],r[-1]+1)
    return crop[s]
only=sys.argv[1:] 
for x in SH:
    if len(x)<9 or (only and x[0] not in only): continue
    n,a,b,_,s,st,L,cx,g=x; N=int(round((b-a)*30))+1
    c=cv2.VideoCapture(s+'.mp4');fps=c.get(5);f0=int(st*fps);c.set(1,f0);F=[]
    for _ in range(int(L*fps)+3): ok,f=c.read(); F.append(f) if ok else 0
    y0,y1=bars(s)
    if s=='h5':y0,y1=135,945
    for i in range(N):
        u=i/max(1,N-1);u=.55*u+.45*(1-(1-u)**2.2);f=F[min(len(F)-1,int(round(u*L*fps)))][y0:y1]
        h=f.shape[0];x0=int(min(max(cx*1920-h/2,0),1920-h));q=f[:,x0:x0+h]
        if h!=1080:q=cv2.resize(q,(1080,1080),interpolation=cv2.INTER_LANCZOS4)
        cv2.imwrite(f'fr/{n}_{i:03d}.jpg',q,[1,96])
    print(n,N,(y0,y1),end='; ')
