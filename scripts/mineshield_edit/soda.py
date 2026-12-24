import cv2,numpy as np,subprocess,sys,math
sys.path.insert(0,'/home/claude/claude-edits-videos/scripts'); import endcard
W=1080; F=60; P=.5; O=-.015; DUR=12.7; TE=21*P+O; CARD0=TE+.62
h=lambda s:tuple(int(s[i:i+2],16) for i in(4,2,0))
FL=dict(blue=('19B5FE','0B4FD8','BDF3FF'),lime=('C6F432','2FB344','F4FFC2'),cola=('FF5A4F','A3122B','FFD0C2'),orange=('FFB020','F2541B','FFF0B8'),green=('5CF2A2','0E9E7A','D9FFEF'),pop=('FF6BD6','5A5BFF','FFE1F7'),
berry=('FF4F9A','B5179E','FFD0E6'),grape=('A56BFF','4B1FB8','E9DAFF'),lemon=('FFE93B','FFA51F','FFFBD1'),aqua=('37F0E4','0A7FC2','DBFFFC'),rose=('FF8FA8','E8336D','FFE6EC'))
# start in the opening, beats, flavour(s), keyed?, x shift
SH=[(52.32,1,('blue',),0),(87.83,1,('blue',),1),(75.05,1,('lime',),1),(72.75,1,('cola',),1),(81.88,2,('orange','lemon'),1),(78.40,1,('green',),1),(74.0,1,('pop',),1),(71.50,2,('berry','rose'),1),
(80.85,1,('grape',),1),(79.28,1,('orange',),1),(70.45,1,('aqua',),1),(76.2,1,('grape',),1),(83.05,1,('cola',),1),(84.0,1,('aqua',),1),(48.86,2,('pop','berry'),1),(77.55,1,('green',),1),(85.88,1,('lemon',),1),(86.66,1,('lime',),1),(99.2,3,('orange',),0)]
cap=cv2.VideoCapture('../s/op.mp4')
def frames(t0,n):
    cap.set(1,int(round(t0*24))); o=[]
    for _ in range(n):
        ok,f=cap.read()
        if not ok: break
        o.append(f)
    return o
AL=np.clip((np.arange(256)-75.)*2,0,255).astype(np.uint8)
ROI={1:(300,1700,1.0),2:(0,1110,1.0),3:(0,1190,1.0),4:(0,960,1.0),5:(800,1920,1.0),6:(640,1780,1.0),7:(950,1900,1.0),8:(680,1840,1.22),9:(0,1060,1.0),10:(0,1090,1.0),11:(860,1920,1.0),12:(630,1790,1.0),13:(0,930,1.05),14:(420,1330,1.0),15:(0,980,1.0),16:(560,1200,1.0),17:(140,1780,1.0)}
def key(f,roi):
    H,W0=f.shape[:2]; bg=(f.min(2)>=247); blk=(f.max(2)<17)&((f.max(2).astype(int)-f.min(2))<6); blk[175:920]=False
    bar=cv2.dilate(cv2.morphologyEx(blk.astype(np.uint8),cv2.MORPH_OPEN,np.ones((7,7),np.uint8)),np.ones((9,9),np.uint8))
    fg=((~bg)&(bar==0)).astype(np.uint8); fg[:,:roi[0]]=0; fg[:,roi[1]:]=0; fg[966:]*=(roi[2]>1.2)
    fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))|(fg&cv2.dilate(cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)),np.ones((13,13),np.uint8)))
    n,l,st,_=cv2.connectedComponentsWithStats(fg,connectivity=8); k=1+int(np.argmax(st[1:,4])); b=(l==k).astype(np.uint8)
    n2,l2,s2,_=cv2.connectedComponentsWithStats(1-b,connectivity=4)
    for i in range(1,n2):
        if s2[i,4]<5000: b[l2==i]=1
    return b*255,st[k]
def sprite(fr,roi):
    K=[key(f,roi) for f in fr]; ar=np.array([k[1][4] for k in K]); ok=ar>.6*np.median(ar); bb=np.array([k[1][:4] for k in K])[ok]; x0,y0=bb[:,0].min(),bb[:,1].min(); x1,y1=(bb[:,0]+bb[:,2]).max(),(bb[:,1]+bb[:,3]).max()
    w,hh=x1-x0,y1-y0; print('bbox',x0,y0,x1,y1,'n',len(K),ok.sum()); s=min(1.38,965/hh,1330/w)*roi[2]; pad=26; o=[]
    for f,(a,_) in zip(fr,K):
        f=f[y0:y1,x0:x1]; a=a[y0:y1,x0:x1]; sz=(int(w*s),int(hh*s)); f=cv2.resize(f,sz,interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(cv2.resize(a,sz,interpolation=cv2.INTER_LINEAR),(0,0),1.1); a=cv2.LUT(a,AL)
        f=cv2.convertScaleAbs(f,alpha=1.03,beta=-6); q=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); q[...,1]=cv2.convertScaleAbs(q[...,1],alpha=1.35); f=cv2.cvtColor(q,cv2.COLOR_HSV2BGR); f=cv2.addWeighted(f,1.5,cv2.GaussianBlur(f,(0,0),1.4),-.5,0)
        f=cv2.copyMakeBorder(f,pad,0,pad,pad,cv2.BORDER_CONSTANT,value=(255,255,255)); a=cv2.copyMakeBorder(a,pad,0,pad,pad,cv2.BORDER_CONSTANT)
        ol=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23))),(0,0),1.2)
        c=np.full_like(f,255); al=a[...,None].astype(np.uint16); c=((f*al+c.astype(np.uint16)*(255-al))//255).astype(np.uint8); o.append((c,ol))
    return o
rng=np.random.RandomState(7)
BB=[(rng.rand(),rng.rand(),8+44*rng.rand()**2.2,.35+.9*rng.rand(),rng.rand()*6.28) for _ in range(70)]     # back bubbles
FB=[(rng.rand(),rng.rand(),50+70*rng.rand(),1.2+.8*rng.rand(),rng.rand()*6.28) for _ in range(6)]           # near bubbles
yy,xx=np.mgrid[0:W,0:W].astype(np.float32)
RAD=np.hypot(xx-W/2,yy-W*.62)/W; ANG=np.arctan2(yy-W*.62,xx-W/2)
BG={}
def base(fl,kind):
    if (fl,kind) not in BG:
        a,b,c=[np.float32(h(x)) for x in FL[fl]]; k=np.clip(RAD*1.25,0,1)[...,None]; g=a*(1-k)+b*k
        if kind==0:   # rays
            r=(np.sin(ANG*12)>0).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),1.2)[...,None]; g=g*(1-r*.20)+c*r*.20
        elif kind==1: # halftone dots growing to the edge
            d=np.hypot((xx+((yy//54)%2)*27)%54-27,yy%54-27); r=np.clip(5+20*RAD-d,0,1)[...,None]; g=g*(1-r*.30)+c*r*.30
        else:         # diagonal stripes
            r=np.clip(np.sin((xx+yy)/38.)*6+.5,0,1)[...,None]; g=g*(1-r*.16)+c*r*.16
        BG[fl,kind]=np.clip(g,0,255).astype(np.uint8)
    return BG[fl,kind]
def bubble(im,x,y,r,col,w=3,near=False):
    if not -r<x<W+r or not -r<y<W+r: return
    S=16; p=(int(x*S),int(y*S)); cv2.circle(im,p,int(r*S),col,w,cv2.LINE_AA,4)
    cv2.ellipse(im,p,(int(r*.68*S),int(r*.68*S)),0,195,250,(255,255,255),max(2,int(r*.11)),cv2.LINE_AA,4)
def fizz(im,t,fl,amp):
    col=tuple(int(v) for v in h(FL[fl][2])); ov=im.copy()
    for u,v,r,s,ph in BB: 
        y=W*1.1-((v*1.2*W+t*s*330+amp*s*60)%(1.2*W)); bubble(ov,u*W+14*math.sin(t*3+ph),y,r,col,3 if r>18 else 2)
    return cv2.addWeighted(ov,.75,im,.25,0)
def near(im,t):
    ov=im.copy()
    for u,v,r,s,ph in FB: bubble(ov,u*W+30*math.sin(t*1.7+ph),W*1.25-((v*1.5*W+t*s*420)%(1.5*W)),r,(255,255,255),6)
    return cv2.addWeighted(cv2.GaussianBlur(ov,(0,0),2.5),.55,im,.45,0)
def paste(im,sp,cx,by,s,rot,alpha=1.):
    c,a=sp; hh,w=a.shape; M=cv2.getRotationMatrix2D((w/2,hh),rot,s); M[0,2]+=cx-w/2; M[1,2]+=by-hh
    c2=cv2.warpAffine(c,M,(W,W),flags=cv2.INTER_LINEAR,borderValue=(255,255,255)); a2=cv2.warpAffine(a,M,(W,W),flags=cv2.INTER_LINEAR)
    sh=cv2.warpAffine(a,M+np.float32([[0,0,22],[0,0,20]]),(W,W)); sh=cv2.resize(cv2.GaussianBlur(cv2.resize(sh,(270,270)),(0,0),3),(W,W))
    k=(255-(sh*.38).astype(np.uint8)).astype(np.uint16)[...,None]; im=(im*k//255).astype(np.uint8)
    A=a2.astype(np.uint16)[...,None]; return ((c2*A+im*(255-A))//255).astype(np.uint8)
T=[];b=0;CL=[]
for i,(t0,n,fl,k) in enumerate(SH):
    fr=frames(t0,int((n*P+(1.1 if i==len(SH)-1 else .02))*24)+1); lim={7:0}
    fr=fr[:16] if i==14 else fr; CL.append(sprite(fr,ROI[i]) if k else fr); T.append((b*P+O,n*P)); b+=n
def back(v):  # overshoot 0->1
    v=min(1,max(0,v)); c=1.9; return 1+(c+1)*(v-1)**3+c*(v-1)**2
def full(i,u):
    f=CL[i][min(int(max(0,u)*24+.01),len(CL[i])-1)]; H,W0=f.shape[:2]
    if i==0:   # crazy eyes: push in to the eyes, pop colours
        x=min(1,u/.5); z=1.12+.5*(x*x*(3-2*x))+.12*math.exp(-max(0,u)/.06); cx,cy=.52+.02*x,.50+.02*x
        g=cv2.convertScaleAbs(f,alpha=1.22,beta=2)
    else: x=min(1,u/2); z=1.02+.10*x+.10*math.exp(-max(0,u)/.08); cx,cy=.50+.03*x,.60; g=cv2.convertScaleAbs(f,alpha=1.12,beta=-3)
    s=H/W/z; hw=s*W/2; X=np.clip(cx*W0,hw,W0-hw); Y=np.clip(cy*H,hw,H-hw); g=cv2.warpAffine(g,np.float32([[s,0,X-hw],[0,s,Y-hw]]),(W,W),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
    q=cv2.cvtColor(g,cv2.COLOR_BGR2HSV); q[...,1]=cv2.convertScaleAbs(q[...,1],alpha=1.45); g=cv2.cvtColor(q,cv2.COLOR_HSV2BGR); return cv2.addWeighted(g,1.6,cv2.GaussianBlur(g,(0,0),1.5),-.6,0)
def scene(i,t):
    a,L=T[i]; u=max(0,t-a); t0,n,fls,k=SH[i]; bt=min(n-1,int(u/P)); v=u-bt*P
    if not k: return full(i,u)
    fl=fls[min(bt,len(fls)-1)]; e=math.exp(-v/.07)
    g=base(fl,(i+bt)%3); M=cv2.getRotationMatrix2D((W/2,W*.62),(t*14)%360 if (i+bt)%3==0 else 0,1.5+.10*e if (i+bt)%3==0 else 1.06+.08*e)
    if (i+bt)%3: d=(t*60)%54; M[0,2]+=0; M[1,2]-=(d-27)*.9
    im=cv2.warpAffine(g,M,(W,W),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); im=fizz(im,t,fl,1-e)
    sp=CL[i][min(int(u*24+.01),len(CL[i])-1)]; sd=1 if i%2 else -1
    q=back(u/.17); s=.55+.45*q; rot=sd*(9*(1-q)); by=W+16+ (1-min(1,u/.10))*240; cx=W/2
    if bt: z=min(1,v/.12); z=1-(1-z)**3; s*=1+.20*z; by+=70*z; rot=-sd*3*z
    s*=1+.035*e*(u>.12); rot+=sd*1.6*math.sin(t*math.pi*2)
    if i==1: s*=1.1; by+=20
    im=paste(im,sp,cx,by,s,rot); return near(im,t)
def wave(t,v,D=.17):   # soda rises from the bottom: mask of the new scene
    p=min(1,v/D); p=1-(1-p)**2; lev=W*(1.12-1.28*p); x=np.arange(W); y=lev+34*np.sin(x/95.+t*20)+18*np.sin(x/41.-t*26)
    return y
CARD=MASK=None
def frame(t):
    global CARD,MASK
    i=max(j for j in range(len(SH)) if T[j][0]<=t+1e-6 or j==0); o=scene(i,t); u=t-T[i][0]
    if i and u<.17:
        y=wave(t,u); pv=scene(i-1,t); m=(yy>=y[None,:]); foam=(np.abs(yy-y[None,:])<13); c=np.where(m[...,None],o,pv); c[foam]=(255,255,255); o=c
        for j in range(14): bubble(o,(j*83+37*i)%W,y[(j*83+37*i)%W]-8-46*((j*.37)%1)*(1+u*6),8+14*((j*.61)%1),(255,255,255),4)
    if t>CARD0:
        if CARD is None: CARD=endcard.card(scene(len(SH)-1,CARD0)); MASK=endcard.mask()
        o=endcard.put(o,CARD,MASK,t,CARD0,DUR)
    return o
if __name__=='__main__':
    if sys.argv[1]=='-':
        ims=[]
        for x in sys.argv[2:]: f=cv2.resize(frame(float(x)),(300,300),interpolation=cv2.INTER_AREA); cv2.putText(f,x,(4,16),0,.5,(0,0,0),3); cv2.putText(f,x,(4,16),0,.5,(0,255,255),1); ims.append(f)
        while len(ims)%8: ims.append(ims[0]*0)
        cv2.imwrite('st.jpg',np.vstack([np.hstack(ims[i:i+8]) for i in range(0,len(ims),8)]))
    else:
        w=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{W} -r {F} -i - -i mix.wav -t {DUR} -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart {sys.argv[1]}",shell=True,stdin=subprocess.PIPE)
        for i in range(int(DUR*F)): w.stdin.write(frame(i/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait()
