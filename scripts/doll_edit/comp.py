import cv2,numpy as np,subprocess,sys,math
sys.path.insert(0,'/home/claude/claude-edits-videos/scripts'); import endcard
W=1080;F=60;P=.4291;G0=.13-.005; g=lambda n:G0+P*n
DUR=12.8; CARD0=11.6
# src, start, beats, cx(start,end), zoom(start,end), transition in: n none, z zoom-through, l/r/u/d slide, f soft flash
SH=[('op1',1.62,2,(.50,.50),(1.0,1.30),'n'),
('op2',20.42,2,(.50,.52),(1.0,1.05),'f'),('op1',13.74,1,(.42,.44),(1.0,1.06),'l'),('op2',8.12,1,(.42,.46),(1.0,1.04),'l'),
('pv2',31.56,2,(.44,.43),(1.14,1.20),'z'),('op1',64.72,1,(.44,.47),(1.0,1.05),'z'),('op1',66.36,1,(.50,.50),(1.0,1.06),'u'),
('op2',63.42,1,(.52,.55),(1.0,1.05),'d'),('op2',67.12,1,(.60,.62),(1.0,1.05),'z'),('op1',57.14,1,(.52,.50),(1.0,1.05),'r'),('op1',59.12,1,(.52,.52),(1.0,1.05),'r'),
('op2',43.74,1,(.36,.36),(1.0,1.07),'z'),('op2',36.88,1,(.62,.64),(1.0,1.05),'l'),('op2',42.10,1,(.47,.47),(1.0,1.06),'z'),('op1',14.98,1,(.50,.50),(1.0,1.08),'z'),
('op2',73.86,1,(.47,.49),(1.0,1.05),'r'),('op2',77.86,2,(.50,.50),(1.0,1.08),'z'),('col',183.64,1,(.50,.50),(1.0,1.05),'u'),
('col',208.32,1,(.50,.50),(1.0,1.05),'f'),('col',209.44,1,(.70,.66),(1.0,1.04),'z'),('col',209.98,1,(.50,.52),(1.0,1.04),'l'),('col',210.70,3,(.54,.56),(1.0,1.08),'z')]
CL=[];T=[];n=0
for i,(s,t0,b,*_) in enumerate(SH):
    c=cv2.VideoCapture(f's/{s}.mp4'); fr=c.get(5); c.set(1,int(round(t0*fr))); a=0 if i==0 else g(n); e=g(n+b); L=(e-a) if i<len(SH)-1 else 1.8
    CL.append(([c.read()[1] for _ in range(int(L*fr)+2)],fr)); T.append((a,e-a)); n+=b
for i,(s,t0,*_) in enumerate(SH):   # never run past the source cut
    if s=='op2' and 43<t0<44:
        fr=CL[i][0]; d=[abs(cv2.resize(x,(96,54)).astype(int)-cv2.resize(y,(96,54)).astype(int)).mean() for x,y in zip(fr,fr[1:])]; ks=[k for k,v in enumerate(d) if v>25]; print('cuts',ks,[round(v) for v in d]); a=ks[0]+1 if ks and ks[0]<4 else 0; e=[k for k in ks if k>=4]; fr=fr[a:(e[0]+1 if e else None)]; CL[i]=(fr,CL[i][1])
print('beats',n,'end',g(n))
yy,xx=np.mgrid[0:W,0:W]/W-.5; VG=np.repeat(((1-.30*np.clip((xx**2+yy**2)*2-.25,0,1))*255).astype(np.uint8)[...,None],3,2)
def grade(f):
    f=cv2.addWeighted(f,1.45,cv2.GaussianBlur(f,(0,0),1.3),-.45,0)
    h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.14); f=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    s=cv2.resize(f,(270,270),interpolation=cv2.INTER_AREA); s=cv2.subtract(s,(175,175,175,0)); b=cv2.resize(cv2.GaussianBlur(s,(0,0),9),(W,W)); f=cv2.addWeighted(f,.965,b,.30,-2)
    return cv2.multiply(f,VG,scale=1/255.)
def shot(i,t,ez=1.,dx=0,dy=0):
    fr,fps=CL[i]; a,L=T[i]; u=max(0,t-a); x=min(1.4 if i==len(SH)-1 else 1.12,u/L); f=fr[min(int(u*fps+.01),len(fr)-1)]; q=SH[i]
    e=x if i in(0,len(SH)-1) else 1-(1-min(1,x))**2; z=q[4][0]+(q[4][1]-q[4][0])*e; cx=q[3][0]+(q[3][1]-q[3][0])*e
    b=(t-G0)/P; v=(b-math.floor(b))*P; z*=1+.022*math.exp(-v/.07)*(i>0)
    z*=ez; H,W0=f.shape[:2]; s=H/W/z; hw=s*W/2; X=np.clip(cx*W0,min(hw,W0/2),max(W0-hw,W0/2)); Y=np.clip(H*(.46 if i==0 else .5),min(hw,H/2),max(H-hw,H/2))
    return cv2.warpAffine(f,np.float32([[s,0,X-hw],[0,s,Y-hw]]),(W,W),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
def zoomblur(f,a):
    if a<.004: return f
    r=f.astype(np.uint16); 
    for k in range(1,6): r+=cv2.warpAffine(f,cv2.getRotationMatrix2D((W/2,W/2),0,1+a*k/5),(W,W),borderMode=cv2.BORDER_REFLECT_101)
    return (r//6).astype(np.uint8)
sm=lambda x:x*x*x*(x*(6*x-15)+10)
CARD=MASK=None
def frame(t):
    global CARD,MASK
    i=max(j for j in range(len(SH)) if T[j][0]<=t+1e-6); a=T[i][0]; A=.085; B=.135   # the cut sits exactly on the beat, the move starts A before it
    nx=i+1 if i+1<len(SH) and T[i+1][0]-t<A else None; o=None
    j=nx if nx is not None else (i if i and t-a<B else None)
    if j is not None:
        c=T[j][0]; k=SH[j][5]; p=sm(min(1,max(0,(t-c+A)/(A+B)))); 
        if k=='z':
            if t<c: q=(t-c+A)/A; o=zoomblur(shot(i,t,1+.42*q*q),.16*q*q)
            else: q=1-(t-c)/B; o=zoomblur(shot(j,t,1+.30*q**3),.14*q*q)
        elif k in 'lrud':
            old=shot(j-1,t); new=shot(j,max(t,c)); d=dict(l=(1,0),r=(-1,0),u=(0,1),d=(0,-1))[k]; off=int(round(W*p)); spd=int(1+150*math.sin(math.pi*p)**1.3)
            big=np.concatenate([old,new] if d[0]+d[1]>0 else [new,old],axis=1 if d[0] else 0); s=off if d[0]+d[1]>0 else W-off
            o=big[:,s:s+W] if d[0] else big[s:s+W]; o=cv2.blur(o,(spd,1) if d[0] else (1,spd))
        elif k=='f': o=shot(i,t)
    if o is None: o=shot(i,t)
    o=grade(o)
    if i and SH[i][5]=='f': fl=.8*math.exp(-(t-a)/.10); o=cv2.addWeighted(o,1-fl,np.full_like(o,255),fl,0) if fl>.01 else o
    if t>CARD0:
        if CARD is None: CARD=endcard.card(grade(shot(len(SH)-1,CARD0))); MASK=endcard.mask()
        o=endcard.put(o,CARD,MASK,t,CARD0,DUR)
    return o
if __name__=='__main__':
    if sys.argv[1]=='-':
        ts=[x for (a,L) in T for x in(a+.15,a+L-.10)]+[11.7,12.5]; ims=[]
        for x in ts: f=cv2.resize(frame(x),(300,300),interpolation=cv2.INTER_AREA); cv2.putText(f,'%.2f'%x,(4,16),0,.5,(0,0,0),3); cv2.putText(f,'%.2f'%x,(4,16),0,.5,(0,255,255),1); ims.append(f)
        while len(ims)%8: ims.append(ims[0]*0)
        cv2.imwrite('st.jpg',np.vstack([np.hstack(ims[i:i+8]) for i in range(0,len(ims),8)]))
    else:
        w=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{W} -r {F} -i - -i mix.wav -t {DUR} -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart {sys.argv[1]}",shell=True,stdin=subprocess.PIPE)
        for i in range(int(DUR*F)): w.stdin.write(frame(i/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait()
