import cv2,os,sys,numpy as np
from plan import S
os.makedirs('fr',exist_ok=True)
for n,a,b,_,s,st,L,cx in S:
    if len(sys.argv)>1 and n not in sys.argv[1:]:continue
    c=cv2.VideoCapture(s+'.mp4');fps=c.get(5);c.set(1,int(st*fps));F=[]
    for _ in range(int(L*fps)+2):
        ok,f=c.read()
        if ok:F.append(f)
    # extra .13 s on both sides for the transitions
    N=int(round((b-a+.26)*30))+1
    for i in range(N):
        x=2*i/(N-1)-1;u=.5+.5*(.45*x+.55*np.sign(x)*abs(x)**2.4) if n!='d12' else 1-(1-i/(N-1))**1.5
        p=u*(len(F)-1);k=int(p);w=p-k;f=F[k]
        x0=int(min(max(cx*1920-540,0),840));cv2.imwrite(f'fr/{n}_{i:03d}.jpg',f[:,x0:x0+1080],[1,96])
