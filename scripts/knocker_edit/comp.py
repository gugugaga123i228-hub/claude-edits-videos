import cv2,numpy as np,subprocess,sys; sys.path.insert(0,'/home/claude/claude-edits-videos/scripts'); import endcard
from PIL import Image,ImageDraw,ImageFont
from shots import *
F=60; W=1080; TE=D+21.9*P; CARD0=TE; DUR=TE+2.6
def load(p,sz=1200):
    c=cv2.VideoCapture(p); o=[]
    while True:
        ok,f=c.read()
        if not ok: break
        o.append(f if f.shape[0]==sz else cv2.resize(f,(sz,sz),interpolation=cv2.INTER_LANCZOS4))
    return o,c.get(5)
SH=[]; t=0
#      transition in: k punch zoom, l/r/u/d push with motion blur, f flash
TR=dict(i0='n',i2='k',i1='k',a0='f',a1='l',a2='k',b0='u',b1='k',c0='r',c1='k',d0='l',d1='k',d2='k',e0='d',f0='r',g0='l',h0='k',y0='k',k0='r',l0='k',m0='l',n0='u',z0='k')
for q in I+S:
    fr,fps=load(f'c/{q[0]}.mkv' if q in I else f'c/{q[0]}_u.mp4'); SH.append((q[0],t,q[3]*P,fr,fps)); t+=q[3]*P
def lut(g,c,off=0):
    x=np.arange(256)/255.; y=np.clip(x+off,0,1)**(1/g); y=np.clip(.5+(y-.5)*c,0,1); return (y*255).astype(np.uint8)
LI=lut(1.25,1.08); LF=lut(1.12,1.10); yy,xx=np.mgrid[0:W,0:W]/W-.5; VG=(1-.55*np.clip((xx**2+yy**2)*2-.12,0,1)**1.2); VG3=np.repeat((VG*255).astype(np.uint8)[...,None],3,2)
def grade(f,intro):
    f=cv2.LUT(f,LI if intro else LF); h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.0 if intro else 1.14); f=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(270,270),interpolation=cv2.INTER_AREA),(0,0),7),(W,W)); f=cv2.addWeighted(f,1,b,.10,-4)
    f=cv2.addWeighted(f,1.5,cv2.GaussianBlur(f,(0,0),1.3),-.5,0)
    return cv2.multiply(f,VG3,scale=1/255.) if intro else f
def shot(k,t):
    n,a,L,fr,fps=SH[k]; u=t-a; x=min(1,max(0,u/L)); cx=cy=.5
    if n=='i1': i=int(49+9*min(1,max(0,u)/(2*P))) if u<2*P else int(64+(u-2*P)*60)
    else: i=int(max(0,u)*fps+.01)
    f=fr[min(i,len(fr)-1)]; z=1.03+.05*x; sx=sy=rot=0
    if n=='i0': z=1.0+.13*x
    if n=='i1':
        for j,kt in enumerate(KN):
            v=t-kt
            if v>=0: z+=.10*(1-np.exp(-v/.02)) if v<.25 else .10; e=np.exp(-v/.05); sx+=16*e*np.sin(v*95+j); sy+=22*e*np.cos(v*80)
        z*=1.45 if u<2*P else 1
        if u<2*P: cx,cy=DOOR
        else: w=min(1,(u-2*P)/.2); w=w*w*(3-2*w); cx,cy,z=DOOR[0]+(.58-DOOR[0])*w,DOOR[1]+(.48-DOOR[1])*w,z*1.45+(1.40-z*1.45)*w
    if t>=D and n!='z0':
        v=(t-D)%P; e=np.exp(-v/.045); z+=.025*e; sy+=5*e
    if TR[n] in'kf': z+=(.17 if n[0]!='i' else .10)*np.exp(-max(0,u)/.055)
    s=1200/W/z; M=np.float32([[s,0,cx*1200-s*(W/2+sx)],[0,s,cy*1200-s*(W/2+sy)]])
    M[0,2]=np.clip(M[0,2],0,1200-s*W); M[1,2]=np.clip(M[1,2],0,1200-s*W)
    o=cv2.warpAffine(f,M,(W,W),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
    return grade(o,n[0]=='i')
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
DOOR=(.56,.37)
KN=[D-3*P+.0,D-2.5*P,D-2*P]
def label(txt):
    f=ImageFont.truetype(endcard.FB,96); im=Image.new('L',(W,190)); d=ImageDraw.Draw(im); d.text(((W-d.textlength(txt,font=f))/2,30),txt,font=f,fill=255); m=np.array(im)
    sh=np.clip(cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9),np.uint8)),(0,0),7).astype(np.float32)*1.1,0,255)/255*.8; return m[...,None]/255.,sh[...,None]
LB=[(label('РАНЬШЕ'),.0,D-3*P),(label('СЕЙЧАС'),D+.03,D+4*P)]
def text(o,t):
    for (m,sh),a,b in LB:
        if a<=t<b:
            al=min(1,(t-a)/.08,(b-t)/.10); y=850; r=o[y:y+190].astype(np.float32); s=1+.25*np.exp(-(t-a)/.05); 
            if s>1.004: M=cv2.getRotationMatrix2D((W/2,95),0,s); m=cv2.warpAffine(m,M,(W,190))[...,None]; sh=cv2.warpAffine(sh,M,(W,190))[...,None]
            r=r*(1-sh*al); r=r*(1-m*al)+255*m*al; o[y:y+190]=r.astype(np.uint8)
    return o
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
    elif TR[n]=='k' and u<.07 and n[0]!='i':   # light zoom blur
        r=o.astype(np.uint16); 
        for z in(1.03,1.06): r+=cv2.warpAffine(o,cv2.getRotationMatrix2D((W/2,W/2),0,z),(W,W))
        o=(r//3).astype(np.uint8)
    fl=0
    if t>=D: fl=.95*np.exp(-(t-D)/.09); 
    for b in(4,8,12,16): 
        v=t-(D+b*P); fl=max(fl,.42*np.exp(-v/.06) if v>=0 else 0)
    if fl>.01: o=cv2.addWeighted(o,1-fl,np.full_like(o,255),fl,0)
    if KN[-1]+.16<t<D: pass
    o=text(o.copy(),t)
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
