import cv2,numpy as np,subprocess,sys,math
sys.path.insert(0,'/home/claude/claude-edits-videos/scripts'); import endcard
W=1080;F=60;P=.45455;G0=.176-.005; g=lambda n:G0+P*n
DUR=23.64; CARD0=22.45; DROP=16
# src, start, beats, centre x,y of the square (share of the frame), zoom start,end, transition, velocity
SH=[('a4',3.55,4,(.50,.42),(1.05,1.30),'n',0),('a1',35.2,3,(.50,.41),(1.25,1.45),'x',0),('a5',58.70,2,(.62,.42),(1.05,1.15),'x',0),('a5',59.64,1,(.50,.36),(1.0,1.06),'x',0),
('a8',87.0,3,(.50,.38),(1.05,1.18),'x',0),('a3',14.75,3,(.52,.45),(1.10,1.45),'x',0),
('a1',8.25,2,(.55,.32),(1.0,1.08),'z',1),('a5',8.6,1,(.50,.42),(1.05,1.12),'l',0),('a5',21.1,2,(.72,.32),(1.35,1.45),'l',1),('a2',4.75,1,(.50,.62),(1.0,1.06),'z',0),
('a9',9.57,2,(.50,.42),(1.05,1.15),'u',1),('a1',15.0,1,(.65,.30),(1.05,1.10),'d',0),('a1',14.0,1,(.50,.62),(1.05,1.12),'u',0),('a9',35.7,2,(.50,.40),(1.05,1.12),'z',1),
('a9',6.75,1,(.50,.42),(1.05,1.10),'r',0),('a5',9.75,1,(.50,.45),(1.05,1.10),'r',0),('a8',49.9,2,(.50,.30),(1.02,1.12),'z',1),
('a5',6.25,2,(.55,.47),(1.05,1.12),'z',1),('a9',33.0,1,(.45,.42),(1.05,1.10),'l',0),('a5',43.8,1,(.50,.40),(1.10,1.25),'z',0),('a9',17.5,2,(.50,.42),(1.05,1.10),'r',0),
('a5',52.0,1,(.50,.45),(1.05,1.12),'u',0),('a9',38.7,1,(.50,.42),(1.05,1.10),'d',0),('a1',22.2,1,(.50,.60),(1.05,1.12),'z',0),('a1',23.5,1,(.50,.42),(1.10,1.2),'r',0),('a1',38.0,1,(.55,.33),(1.10,1.20),'l',0),
('a5',29.0,1,(.45,.56),(1.05,1.12),'l',0),('a8',73.82,1,(.50,.295),(1.05,1.12),'u',0),('a2',4.95,1,(.50,.62),(1.12,1.22),'z',0),('a9',44.2,1,(.50,.42),(1.05,1.12),'l',0),('a5',15.5,1,(.50,.62),(1.05,1.18),'u',0),
('a1',12.02,3.62,(.50,.36),(1.0,1.18),'z',0)]
def vel(x): return x if x<=0 else min(1.,x)*1.45-.45*min(1.,x)**2+max(0,x-1)*.55  # fast in, slow out
from functools import lru_cache
enc=lambda f:cv2.imencode('.jpg',f,[1,96])[1]
@lru_cache(24)
def im_(i,k): return cv2.imdecode(CL[i][0][k],1)
CL=[];T=[];n=0
for i,s in enumerate(SH):
    c=cv2.VideoCapture(f's/{s[0]}.mp4'); fr=c.get(5); c.set(1,int(round(s[1]*fr))); a=0 if i==0 else g(n); e=min(DUR,g(n+s[2])); L=e-a; N=int((L+.12)*fr)+3
    im=[];q=[]
    for _ in range(N):
        ok,f=c.read()
        if ok: im.append(enc(f)); q.append(cv2.resize(f,(54,96)).astype(int))
    d=[abs(x-y).mean() for x,y in zip(q,q[1:])]; m=np.median(d); ks=[k for k,v in enumerate(d) if v>max(16,6*m)]
    h=[k for k in ks if k<9]; t=[k for k in ks if k>=len(d)*.72]; mid=[k for k in ks if k not in h+t]
    if len(sys.argv)>1 and sys.argv[1]=='-' and ks: print(i,s[:3],'source cuts at',[round(s[1]+(k+1)/fr,3) for k in ks],'MID!' if mid else '')
    im=im[(h[-1]+1 if h else 0):(t[0]+1 if t else None)]; CL.append((im,fr)); T.append((a,L)); n+=s[2]
print('beats',n,'end',g(n))
yy,xx=np.mgrid[0:W,0:W]/W-.5; VG=np.repeat(((1-.42*np.clip((xx**2+yy**2)*2-.18,0,1))*255).astype(np.uint8)[...,None],3,2)
SC=np.clip(128+(np.arange(256)-128.)*1.10+3,0,255).astype(np.uint8)
def grade(f,cold):
    f=cv2.addWeighted(f,1.4,cv2.GaussianBlur(f,(0,0),1.3),-.4,0); h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=.22 if cold else 1.22); f=cv2.LUT(cv2.cvtColor(h,cv2.COLOR_HSV2BGR),SC)
    if cold: f=cv2.convertScaleAbs(f,alpha=.88); b=f[...,0]; f[...,0]=cv2.add(b,10)
    s=cv2.subtract(cv2.resize(f,(270,270),interpolation=cv2.INTER_AREA),(165,165,165,0)); f=cv2.addWeighted(f,1,cv2.resize(cv2.GaussianBlur(s,(0,0),9),(W,W)),.3,0)
    return cv2.multiply(f,VG,scale=1/255.)
def shot(i,t,ez=1.):
    fr,fps=CL[i]; a,L=T[i]; u=max(0,t-a); x=min(1.15,u/L); s=SH[i]; k=(vel(u/L)*L if s[6] else u)*fps*min(1,len(fr)/((L+.05)*fps)); k0=min(int(k+.01),len(fr)-1); f=im_(i,k0)
    e=x if a<g(DROP)-.01 or i==len(SH)-1 else 1-(1-min(1,x))**2; z=s[4][0]+(s[4][1]-s[4][0])*e
    b=(t-G0)/P; v=(b-math.floor(b))*P; D=t>=g(DROP)-1e-4; z*=1+(.045 if D else .012)*math.exp(-v/.075)*(i>0); sx=sy=0
    if D:
        w=t-g(DROP); A=.016*math.exp(-v/.09)+(.03*math.exp(-w/.22)); sx=A*math.sin(t*71); sy=A*math.cos(t*83); z*=1+A*1.2
    z*=ez; H,W0=f.shape[:2]; sc=W0/W/z; hw=sc*W/2; X=np.clip((s[3][0]+sx)*W0,hw,W0-hw); Y=np.clip(s[3][1]*H+sy*W0,hw,H-hw)
    return cv2.warpAffine(f,np.float32([[sc,0,X-hw],[0,sc,Y-hw]]),(W,W),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
def zoomblur(f,a):
    if a<.004: return f
    r=f.astype(np.uint16)
    for k in range(1,6): r+=cv2.warpAffine(f,cv2.getRotationMatrix2D((W/2,W/2),0,1+a*k/5),(W,W),borderMode=cv2.BORDER_REFLECT_101)
    return (r//6).astype(np.uint8)
sm=lambda x:x*x*x*(x*(6*x-15)+10)
CARD=MASK=None
def frame(t):
    global CARD,MASK
    i=max(j for j in range(len(SH)) if T[j][0]<=t+1e-6); A=.075; B=.12
    nx=i+1 if i+1<len(SH) and T[i+1][0]-t<(.2 if SH[i+1][5]=='x' else A) else None; j=nx if nx is not None else (i if i and t-T[i][0]<.2 else None); o=None
    if j is not None:
        c=T[j][0]; k=SH[j][5]; p=sm(min(1,max(0,(t-c+A)/(A+B))))
        if k=='x': q=sm(min(1,max(0,(t-c+.16)/.32))); o=cv2.addWeighted(shot(j-1,t),1-q,shot(j,max(t,c)),q,0)
        elif k=='z' and -A<=t-c<B:
            if t<c: q=(t-c+A)/A; o=zoomblur(shot(i,t,1+.42*q*q),.16*q*q)
            else: q=1-(t-c)/B; o=zoomblur(shot(j,t,1+.30*q**3),.14*q*q)
        elif k in 'lrud' and p<1 and t-c>=-A:
            old=shot(j-1,t); new=shot(j,max(t,c)); d=dict(l=(1,0),r=(-1,0),u=(0,1),d=(0,-1))[k]; off=int(round(W*p)); spd=int(1+150*math.sin(math.pi*p)**1.3)
            big=np.concatenate([old,new] if d[0]+d[1]>0 else [new,old],axis=1 if d[0] else 0); s=off if d[0]+d[1]>0 else W-off
            o=big[:,s:s+W] if d[0] else big[s:s+W]; o=cv2.blur(o,(spd,1) if d[0] else (1,spd))
    if o is None: o=shot(i,t)
    D=g(DROP); o=grade(o,t<D-1e-4)
    if t>=D-1e-4:
        b=(t-G0)/P; v=(b-math.floor(b))*P; r=int(round((16*math.exp(-(t-D)/.16) if t<D+.6 else 0)+(7*math.exp(-v/.05) if int(b+1e-3)%4==0 else 0)))
        if r: o=o.copy(); o[...,2]=np.roll(o[...,2],r,1); o[...,0]=np.roll(o[...,0],-r,1)
        for c,a,w in((D,.9,.11),(g(32),.55,.09),(g(48),.55,.09)):
            if t>=c-1e-4: fl=a*math.exp(-(t-c)/w); o=cv2.addWeighted(o,1-fl,np.full_like(o,255),fl,0) if fl>.012 else o
    elif t>D-.30: o=cv2.convertScaleAbs(o,alpha=1-.75*((t-D+.30)/.30)**2)      # dip to dark right before the drop
    if t<.25: o=cv2.convertScaleAbs(o,alpha=.35+.65*t/.25)
    if t>CARD0:
        if CARD is None: CARD=endcard.card(grade(shot(len(SH)-1,CARD0),False)); MASK=endcard.mask()
        o=endcard.put(o,CARD,MASK,t,CARD0,DUR)
    return o
if __name__=='__main__':
    if sys.argv[1]=='-':
        ts=[x for (a,L) in T for x in(a+.13,a+L-.09)]+[22.9,23.3]; ims=[]
        for x in ts: f=cv2.resize(frame(x),(240,240),interpolation=cv2.INTER_AREA); cv2.putText(f,'%.2f'%x,(4,16),0,.5,(0,0,0),3); cv2.putText(f,'%.2f'%x,(4,16),0,.5,(0,255,255),1); ims.append(f)
        while len(ims)%10: ims.append(ims[0]*0)
        cv2.imwrite('st.jpg',np.vstack([np.hstack(ims[i:i+10]) for i in range(0,len(ims),10)]))
    else:
        w=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{W} -r {F} -i - -i mix.wav -t {DUR} -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart {sys.argv[1]}",shell=True,stdin=subprocess.PIPE)
        for i in range(int(DUR*F)): w.stdin.write(frame(i/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait()
