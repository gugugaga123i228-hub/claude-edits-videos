import cv2,numpy as np,subprocess,sys; sys.path.insert(0,'/home/claude/claude-edits-videos/scripts'); import endcard
from PIL import Image,ImageDraw,ImageFont
from shots import *
F=60; W=1080; TE=D+22.7*P; CARD0=TE+.25; DUR=TE+2.7
def clip(t0,L):
    c=cv2.VideoCapture('s/tr.mp4'); f0=int(round(t0*24)); c.set(1,f0); o=[]
    for _ in range(int(L*24)+3):
        ok,f=c.read()
        if not ok: break
        o.append(f)
    return o
SH=[]; t=0
for q in I+S:
    L=(D-t if q[2] is None else q[2]) if q in I else q[2]*P
    fr=clip(q[1],L+(1.1 if q[0]=='z' else .2)); fr=fr[:32] if q[0]=='z' else fr; SH.append((q[0],t,L,fr,q)); t+=L
TR={q[0]:q[5] for q in I+S}
def lut(g,c,off=0):
    x=np.arange(256)/255.; y=np.clip(x+off,0,1)**(1/g); y=np.clip(.5+(y-.5)*c,0,1); return (y*255).astype(np.uint8)
LI=lut(1.14,1.04); LF=lut(1.06,1.05); yy,xx=np.mgrid[0:W,0:W]/W-.5; VG=(1-.55*np.clip((xx**2+yy**2)*2-.12,0,1)**1.2); VG3=np.repeat((VG*255).astype(np.uint8)[...,None],3,2)
def grade(f,intro):
    f=cv2.LUT(f,LI if intro else LF); h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.08 if intro else 1.17); f=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(270,270),interpolation=cv2.INTER_AREA),(0,0),7),(W,W)); f=cv2.addWeighted(f,1,b,.10,-4)
    f=cv2.addWeighted(f,1.75,cv2.GaussianBlur(f,(0,0),1.3),-.75,0)
    return cv2.multiply(f,VG3,scale=1/255.) if intro else f
def shot(k,t):
    n,a,L,fr,q=SH[k]; u=t-a; x=min(1.,max(0.,u/L)); f=fr[min(int(max(0,u)*24+.01),len(fr)-1)]; H0,W0=f.shape[:2]
    e=x*x*(3-2*x); cx=q[3][0]+(q[3][1]-q[3][0])*e; z=q[4][0]+(q[4][1]-q[4][0])*x; sy=0; cy=.5
    if n=='i1': z+=.05*np.exp(-max(0,u)/.09)+.05*(np.exp(-(u-.36)/.09) if u>.36 else 0)
    if t>=D:
        b=(t-D)/P; v=(b-int(b))*P; g=np.exp(-v/.05); hit=int(b)%4==2 and n!='z'; z+=(.045 if hit else .015)*g; sy=(9 if hit else 3)*g
    if TR[n] in 'kf': z+=(.15 if k>=len(I) else .06)*np.exp(-max(0,u)/.055)
    if n=='i2':   # the wide logo: keep the whole width, blurred copy behind
        s=W/W0*1.0; w=cv2.resize(f,(W,int(H0*s)),interpolation=cv2.INTER_AREA); bg=cv2.GaussianBlur(cv2.resize(cv2.resize(f[:,420:1500],(135,135)),(W,W)),(0,0),18)
        zz=1.0+.06*x; w=cv2.warpAffine(w,cv2.getRotationMatrix2D((W/2,w.shape[0]/2),0,zz),(W,w.shape[0])); y=(W-w.shape[0])//2; o=(bg*.45).astype(np.uint8); m=np.ones((w.shape[0],1,1),np.float32); r=np.linspace(0,1,70)[:,None,None]; m[:70]=r; m[-70:]=r[::-1]; o[y:y+w.shape[0]]=(o[y:y+w.shape[0]]*(1-m)+w*m).astype(np.uint8); return grade(o,True)
    s=H0/W/z; hw=s*W/2; X=np.clip(cx*W0,hw,W0-hw); Y=np.clip(cy*H0-s*sy,hw,H0-hw)
    o=cv2.warpAffine(f,np.float32([[s,0,X-hw],[0,s,Y-hw]]),(W,W),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
    if n=='z': o=cv2.convertScaleAbs(o,alpha=.90)
    return grade(o,n[0]=='i')
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
CARD=None; MASK=None
def frame(t):
    global CARD,MASK
    k=max(i for i in range(len(SH)) if SH[i][1]<=t+1e-6); n,a,L,_,_=SH[k]; u=t-a; T=.15
    o=shot(k,t)
    if k and TR[n] in 'lrud' and u<T:
        p=ease((u+.02)/T); q=shot(k-1,t); dx,dy=dict(l=(1,0),r=(-1,0),u=(0,1),d=(0,-1))[TR[n]]; off=int(W*(1-p)); v=int(150*(1-p)**1.1)
        c=np.zeros_like(o)
        if dx: 
            c=np.hstack([q,o]) if dx>0 else np.hstack([o,q]); x0=W-off if dx>0 else off; c=c[:,x0:x0+W]
        else: 
            c=np.vstack([q,o]) if dy>0 else np.vstack([o,q]); y0=W-off if dy>0 else off; c=c[y0:y0+W]
        o=cv2.blur(c,(max(1,v),1) if dx else (1,max(1,v)))
    elif TR[n]=='k' and u<.07 and t>=D:   # light zoom blur
        r=o.astype(np.uint16); 
        for z in(1.03,1.06): r+=cv2.warpAffine(o,cv2.getRotationMatrix2D((W/2,W/2),0,z),(W,W))
        o=(r//3).astype(np.uint8)
    fl=0
    if t<.35: o=cv2.convertScaleAbs(o,alpha=min(1,t/.3+.12))
    if TR[n]=='w': fl=.9*np.exp(-u/.16)
    if t>=D: fl=.95*np.exp(-(t-D)/.09); 
    for b in(6,14): 
        v=t-(D+b*P); fl=max(fl,.42*np.exp(-v/.06) if v>=0 else 0)
    if fl>.01: o=cv2.addWeighted(o,1-fl,np.full_like(o,255),fl,0)
    if t>CARD0:
        if CARD is None: CARD=endcard.card(shot(len(SH)-1,CARD0)); MASK=endcard.mask()
        o=endcard.put(o,CARD,MASK,t,CARD0,DUR)
    return o
if __name__=='__main__':
    if sys.argv[1]=='-':
        ims=[]
        for x in sys.argv[2:]: f=cv2.resize(frame(float(x)),(300,300),interpolation=cv2.INTER_AREA); cv2.putText(f,x,(4,16),0,.5,(0,255,255),1); ims.append(f)
        while len(ims)%8: ims.append(ims[0]*0)
        cv2.imwrite('st.jpg',np.vstack([np.hstack(ims[i:i+8]) for i in range(0,len(ims),8)]))
    else:
        w=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{W} -r {F} -i - -i mix.wav -t {DUR:.3f} -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart {sys.argv[1]}",shell=True,stdin=subprocess.PIPE)
        for i in range(int(DUR*F)): w.stdin.write(frame(i/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait()
