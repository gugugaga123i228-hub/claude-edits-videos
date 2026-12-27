import cv2,numpy as np,math,subprocess,sys,colorsys
sys.path.insert(0,'/home/claude/claude-edits-videos/scripts'); import endcard,art
cv2.setNumThreads(1)
W,H=1080,1920;F=60;K=1.875; P=.35725; T0=.025; DUR=28.33; B=lambda n:T0+8*P*n; G=lambda k:T0+P*k
HIT=[0,1.5,3,4,5,6]; HT=np.array(sorted(B(b)+P*h for b in range(-1,11) for h in HIT))
sm=lambda x:(lambda v:v*v*(3-2*v))(min(1.,max(0.,x)))
back=lambda x:0 if x<=0 else (1 if x>=1 else 1+2.7*(x-1)**3+1.7*(x-1)**2)   # overshoot pop
pul=lambda t,d=.12:(lambda a:math.exp(-a/d))(t-HT[HT<=t+1e-4].max())
A=np.load('matte.npy'); pose=np.load('pose.npy')[...,:2]*K
from scipy.signal import savgol_filter as sg
pose=sg(pose,9,2,axis=0); hL=pose[:,[16,18,20,22]].mean(1); hR=pose[:,[15,17,19,21]].mean(1); head=pose[:,[7,8,0]].mean(1)
def at(a,t): x=min(len(a)-1.001,max(0,t*30)); i=int(x); return a[i]*(1-(x-i))+a[i+1]*(x-i)
WD=art.world(W+160,H+160); GOLD=[(0,1,.97,.75),(.5,1,.8,.3),(1,.95,.5,.12)]
gR=art.gift(230,230,(.86,.12,.2),(.55,.03,.12),(1,.8,.3)); gG=art.gift(230,230,(.1,.55,.42),(.03,.3,.25),(1,.85,.4)); gR2,gG2=gR.copy(),gG.copy()
for q_ in(gR2,gG2): q_[:95]=0
PL=np.median(hL[186:234],0); PR=np.median(hR[186:234],0); PY=max(np.percentile(hL[186:234,1],85),np.percentile(hR[186:234,1],85))+34
bR=art.bauble(80,(.85,.1,.2),(.4,0,.08)); bB=art.bauble(80,(.15,.4,.9),(.03,.1,.4)); bG=art.bauble(80,(1,.72,.2),(.6,.3,.03))
fA=art.flake(150); fB=art.flake(90,None,1); fC=art.flake(300,20); SL=art.sleigh(); COL=[(1,.25,.2),(1,.8,.2),(.25,.85,.4),(.3,.55,1),(.95,.4,.9)]; BU=[art.bulb(26,c) for c in COL]
T27=art.text(['2027'],385,1080,GOLD,(.3,.03,.15,1),26); TN=art.text(['З Новим','роком!'],205,1080,GOLD,(.25,.03,.12,1),28); NUM={n:art.text([n],900,1080,GOLD,(.3,.03,.15,1),34) for n in '321'}
YY,XX=np.mgrid[0:H,0:W]; VG=np.repeat(((1-.38*np.clip(((XX/W-.5)**2*1.1+(YY/H-.5)**2)*2.4-.25,0,1))*255).astype(np.uint8)[...,None],3,2)
def ray_bg():
    a=np.arctan2(YY[::2,::2]-900,XX[::2,::2]-540); return a.astype(np.float32),np.hypot(YY[::2,::2]-900,XX[::2,::2]-540).astype(np.float32)
RA,RR=ray_bg()
def put(d,im,cx,cy,s=1.,rot=0.,al=1.,add=False):
    if s<.01 or al<.01: return
    h,w=im.shape[:2]; r=math.hypot(w,h)*s/2+3; x0,y0,x1,y1=max(0,int(cx-r)),max(0,int(cy-r)),min(W,int(cx+r)+1),min(H,int(cy+r)+1)
    if x1<=x0 or y1<=y0: return
    M=cv2.getRotationMatrix2D((w/2,h/2),rot,s); M[0,2]+=cx-w/2-x0; M[1,2]+=cy-h/2-y0
    if s<.55: im=cv2.GaussianBlur(im,(0,0),.35/s)
    q=cv2.warpAffine(im,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
    if al<1: q=cv2.convertScaleAbs(q,alpha=al)
    R=d[y0:y1,x0:x1]; a=cv2.merge([255-q[...,3]]*3); R[:]=cv2.add(R if add else cv2.multiply(R,a,scale=1/255.),q[...,:3])
def glow(d,L,s=10,k=1.):  # half-size additive light layer
    q=cv2.resize(L,(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(q,(0,0),s); x=cv2.addWeighted(cv2.resize(L,(W,H)),1,cv2.resize(b,(W,H)),1.6*k,0); cv2.add(d,x,d)
RNG=np.random.default_rng(7)
def firework(L,t,tb,x,y,c,R=230,n=64,seed=0):
    a=t-tb
    if a<0 or a>1.5: return
    g=np.random.default_rng(seed); th=g.random(n)*6.283; v=.45+.55*g.random(n)**.5; f=max(0,1-a/1.5)**1.3; e=lambda q:1-math.exp(-3.6*max(0,q))
    for i in range(n):
        r1,r0=R*v[i]*e(a),R*v[i]*e(a-.10); gy=70*a*a; p=lambda r:(int((x+math.cos(th[i])*r)*8),int((y+math.sin(th[i])*r+gy)*8)); m=f*(.6+.4*math.sin(a*40+i))if a>.5 else f
        cv2.line(L,p(r0),p(r1),[min(255,int(q*255*m)) for q in c[::-1]],2,cv2.LINE_AA,3)
        if i%3==0: cv2.circle(L,p(r1),14,[int(255*m)]*3,-1,cv2.LINE_AA,3)
SN=[(RNG.random((n,4))) for n in(150,70,16)]
def snow(L,t,k,wind=0,gust=1.,hd=None):
    sp,rad=((70,150),(130,260),(230,420))[k],((1.,2.2),(2.2,4.),(7,13))[k]
    for x,y,a,b in SN[k]:
        X=(x*620+wind*t*(.5+b)+18*math.sin(t*1.3+a*6.28))%620-40; Y=(y*1040+t*gust*(sp[0]+a*(sp[1]-sp[0])))%1040-40; v=int((190,235,105)[k]*(.6+.4*b))
        if hd is not None: v=int(v*min(1,max(0,(math.hypot(X-hd[0]/2,Y-hd[1]/2)-95)/40)))
        cv2.circle(L,(int(X*8),int(Y*8)),int((rad[0]+b*(rad[1]-rad[0]))*8),(v,v,v),-1,cv2.LINE_AA,3)
def spark(L,x,y,r,v):
    for dx,dy in((1,0),(0,1)): cv2.line(L,(int(x-dx*r),int(y-dy*r)),(int(x+dx*r),int(y+dy*r)),(int(120*v),int(215*v),int(255*v)),1,cv2.LINE_AA)
    cv2.circle(L,(int(x),int(y)),max(1,int(r*.18)),(int(200*v),int(240*v),int(255*v)),-1,cv2.LINE_AA)
LUT=np.clip(255*(np.arange(256)/255.)**.66*1.04,0,255).astype(np.uint8); LUT9=np.clip(255*(np.arange(256)/255.)**.56*1.04,0,255).astype(np.uint8); LUT0=np.clip(255*(np.arange(256)/255.)**.86,0,255).astype(np.uint8)
CA=np.clip((np.arange(256)-40)*255/175.,0,255).astype(np.uint8)
def person(i,U):
    a=cv2.GaussianBlur(cv2.LUT(cv2.resize(A[i],(W,H),interpolation=cv2.INTER_CUBIC),CA),(0,0),1.1)
    if 340<=i<=752:
        yk=np.arange(H); hp,kn=pose[i][23],pose[i][25]; xm=np.interp(yk,[hp[1],max(hp[1]+10,kn[1])],[hp[0],kn[0]])+np.interp(yk,[hp[1]-60,hp[1]+40],[150,108]); m=np.clip((xm[:,None]-np.arange(W)[None])/24.,0,1); m[:int(hp[1]-60)]=1; a=(a*m).astype(np.uint8)
    p=cv2.LUT(U,LUT if i<772 else LUT9); h=cv2.cvtColor(p,40); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.08); p=cv2.cvtColor(h,54); return p,a
def comp(d,p,a): m=cv2.merge([a]*3); d[:]=cv2.add(cv2.multiply(d,255-m,scale=1/255.),cv2.multiply(p,m,scale=1/255.))
def rim(d,a,c,k=1.,s=9):
    q=cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),s); q=cv2.resize(q,(W,H)); cv2.add(d,cv2.merge([cv2.convertScaleAbs(q,alpha=k*v) for v in c[::-1]]),d)
def world(t,z=1.,tint=None):
    o=80+22*math.sin(t*.5); d=cv2.warpAffine(WD,np.float32([[z,0,W/2-(W/2+o)*z],[0,z,H/2-(H/2+70)*z]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if tint is not None: d=cv2.convertScaleAbs(cv2.multiply(d,np.array([*tint,0],np.float64)))
    return d
NZ=sum(cv2.resize(np.random.default_rng(q).random((8*2**q,5*2**q)).astype(np.float32),(W//4,H//4),interpolation=cv2.INTER_CUBIC)*.5**q for q in range(5))/1.9
CARD=[None]
def scene(t,U):
    i=min(849,int(t*30+.02)); b=int((t-T0)/(8*P)+1e-4) if t>=T0 else 0; b=min(b,9); u=t-B(b); k=u/P; pu=pul(t); L=np.zeros((H//2,W//2,3),np.uint8); Lf=L.copy(); l=at(hL,t); r=at(hR,t); hd=at(head,t)
    if b==0:
        d=cv2.LUT(U,LUT0); snow(Lf,t,1,hd=hd); snow(Lf,t,2,hd=hd); glow(d,cv2.convertScaleAbs(Lf,alpha=sm(t/1.2)*.8),4,.5); return d
    p,a=person(i,U)
    if b==1:
        d=cv2.resize(cv2.GaussianBlur(cv2.resize(U,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),9),(W,H)); d=cv2.convertScaleAbs(d,alpha=1.0-.45*sm(u/.4)); n=min(3,int(k/2)); q=k/2-n; snow(L,t,0); snow(L,t,1); glow(d,L,4,.6)
        if n<3: s=back(q/.35)*(1-.06*q); put(d,NUM['321'[n]],540,640-40,s,0,1-sm((q-.82)/.18)); rim(d,a,(1,.7,.3),.35+.3*pu)
        else:
            e=sm(q); d=cv2.convertScaleAbs(d,alpha=1-.8*e)
            for j in range(70): th=j*2.399; R=(1-((q*1.6+j*.137)%1))*620; cv2.line(L,(int(270+math.cos(th)*R),int(480+math.sin(th)*R)),(int(270+math.cos(th)*(R+30)),int(480+math.sin(th)*(R+30))),(90,190,255),1,cv2.LINE_AA)
            glow(d,cv2.convertScaleAbs(L,alpha=e),6); rim(d,a,(1,.75,.35),.4+1.2*e)
        comp(d,p,a); snow(Lf,t,2,hd=hd); glow(d,Lf,4,.4); return d
    if b in(2,4,5,8,9):
        d=world(t,1.06+.03*pu*(b==2)); snow(L,t,0)
        fw={2:((0,150,260,0),(3,410,200,1),(5,270,150,2)),4:((0,130,220,1),(1.5,420,300,3),(3,270,130,0)),5:((0,270,150,4),(4,120,230,2)),8:((0,430,200,0),(3,110,180,3),(5,300,120,1)),9:((0,130,230,0),(1,420,200,1),(1.5,270,120,2),(3,120,330,3),(3.6,430,360,4),(4.4,270,210,0),(5.2,140,160,2),(6,400,150,1))}[b]
        for s,x,y,c in fw: firework(L,t,B(b)+s*P,x,y,COL[c],210 if b!=9 else 250,seed=b*10+int(s*2))
        glow(d,L,8)
    if b==2:
        rim(d,a,(1,.75,.45),.45+.25*pu); comp(d,p,a)
        for q,im,dl in((PL,gR2,0),(PR,gG2,.06)): e_=t-HT[HT<=t+1e-4].max(); put(d,im,q[0]+(-22 if im is gR2 else 22),PY+75*1.05+(1-sm((u-dl)/.25))*560+16*math.exp(-e_/.07),back((u-dl)/.3)*1.05,(-3 if im is gR2 else 3))
        for q in(l,r):
            for j in range(26):
                th=math.pi+j*math.pi/25; e=t-HT[HT<=t+1e-4].max(); R=(30+j%5*14)*(1-math.exp(-9*e)); f=max(0,1-e/.34); cv2.circle(Lf,(int((q[0]/2+math.cos(th)*R*1.5)*8),int((q[1]/2+26+math.sin(th)*R*.8)*8)),int((1.5+j%3)*8),[int(230*f)]*3,-1,cv2.LINE_AA,3)
    elif b==3:
        w=np.sin(RA*14+t*1.6); base=np.where(w>0,1.,.0)[...,None]; f=np.clip(1.15-RR/1150,.35,1.1)[...,None]; c1=np.array([48,28,190.]);c2=np.array([60,170,252.]); d=cv2.resize(((base*c2+(1-base)*c1)*f).clip(0,255).astype(np.uint8),(W,H))
        put(d,T27,540,560,back(u/.32)*(1+.035*pu),2.2*math.sin(t*3)); snow(L,t,1); glow(d,L,4,.4)
        o=cv2.dilate(cv2.resize(a,(W//2,H//2)),cv2.getStructuringElement(2,(15,15))); o=cv2.GaussianBlur(cv2.resize(o,(W,H)),(0,0),1.6); sh=cv2.warpAffine(o,np.float32([[1,0,16],[0,1,20]]),(W,H)); comp(d,np.zeros_like(d),cv2.convertScaleAbs(sh,alpha=.4)); comp(d,np.full_like(d,255),o); comp(d,p,a)
        c=(l+r)/2; 
        for j in range(12): th=j*.5236+t*.8; R=95+30*(j%2)+26*pu; spark(Lf,c[0]/2+math.cos(th)*R*1.15,c[1]/2-8+math.sin(th)*R*.85,(9+7*(j%3))*(.6+.6*pu),1)
    elif b==4:
        rim(d,a,(.6,.7,1),.5+.2*pu); comp(d,p,a)
        for q in(l,r): 
            for j in range(5): th=j*1.2566+t*4; spark(Lf,q[0]/2+math.cos(th)*48,q[1]/2+math.sin(th)*48,7+8*pu,.9)
        if k>=4:   # what he sees through the binoculars
            e=(k-4)/4; d=world(t,1.0); z=1.75; cx,cy=80+W*.80-40,(H+160)*.13+20; d=cv2.warpAffine(WD,np.float32([[z,0,W/2-(W+160)*.80*z],[0,z,H*.47-(H+160)*.13*z]]),(W,H),borderMode=cv2.BORDER_REFLECT); L[:]=0; snow(L,t,1); firework(L,t,B(4)+4*P,120,330,COL[1],150,seed=5); firework(L,t,B(4)+5.5*P,430,560,COL[0],150,seed=6); glow(d,L,8); put(d,SL,-150+1300*(.10+.75*e),H*.47-60*math.sin(e*3)+30,1.0,7*math.cos(e*3))
            m=np.zeros((H//2,W//2),np.uint8); s=.6+.4*back((k-4)/.8)
            for x in(158,382): cv2.circle(m,(x,451),int(212*s),255,-1,cv2.LINE_AA)
            m=cv2.GaussianBlur(cv2.resize(m,(W,H)),(0,0),5); d=cv2.multiply(d,cv2.merge([m]*3),scale=1/255.); Lf[:]=0
    elif b==5:
        rim(d,a,(1,.8,.5),.4+.2*pu); pts=[(-60,l[1]+190),tuple(l),(hd[0],min(l[1],r[1])-30+0*hd[1]),tuple(r),(W+60,r[1]+190)]; segs=[]; e=sm(u/.45)
        for (x0,y0),(x1,y1),dr in((pts[0],pts[1],110),(pts[1],pts[3],-0),(pts[3],pts[4],110)):
            n=5 if dr else 6; sag=dr if dr else 300+14*math.sin(t*5)
            segs.append([(x0+(x1-x0)*q/24,y0+(y1-y0)*q/24+sag*4*(q/24)*(1-q/24)*(1 if dr else 1)) for q in range(25)])
        def draw(S,j0):
            cv2.polylines(d,[np.int32(np.array(S)*8)],False,(40,85,30),7,cv2.LINE_AA,3)
            for j,q in enumerate(range(2,24,4)):
                x,y=S[q]; c=(j+j0)%5; on=(int(k+1e-3)+j)%2; put(d,BU[c],x,y+38,1.15*(1+.12*pu*on),6*math.sin(t*4+j),1 if on else .72)
                if on: cv2.circle(Lf,(int(x/2),int(y/2+22)),11,[int(150*v) for v in COL[c][::-1]],-1,cv2.LINE_AA)
        comp(d,p,a); draw(segs[1],1); draw(segs[0],3); draw(segs[2],0)
    elif b==6:
        d=world(t,1.12+.04*pu,(1.05,.85,.8)); snow(L,t,0); glow(d,L,4,.6); X,Y=hd[0],hd[1]-10; hw=abs(r[0]-l[0])*.62; items=[]
        for j in range(10): th=j*.6283+t*2.6; items.append((math.sin(th),X+math.cos(th)*hw,Y+math.sin(th)*70-20*math.sin(t*3+j),[fA,bR,fB,bG,fA,bB,fB,bR,fA,bG][j],j))
        def dr(front):
            for z,x,y,im,j in sorted(items,key=lambda q:q[0]):
                if (z>0)==front: put(d,im,x,y,(.52 if im is fA else .8 if im is fB else .62)*(.8+.25*z)*back(u/.35)*(1+.12*pu),t*60+j*40 if im is fA or im is fB else 8*math.sin(t*5+j),1)
        dr(False); rim(d,a,(.65,.85,1),.55+.35*pu,11); comp(d,p,a); items=[(z,x,y+150 if z>.0 else y,im,j) for z,x,y,im,j in items]; dr(True)
        for q in(l,r):
            for j in range(4): th=j*1.571+t*5; spark(Lf,q[0]/2+math.cos(th)*40,q[1]/2+math.sin(th)*40,8+8*pu,.9)
    elif b==7:
        d=world(t,1.2+.1*sm(u/2.8),(1.15,.85,.65)); q=r if u<9 else r; c=q; put(d,fC,540,640,(1.25*back(u/.4))*(1+.05*pu),t*28,.55,True); rim(d,a,(.5,.8,1),.6+.35*pu,11); comp(d,p,a)
        for j in range(90):
            th=j*2.399; f=((u*1.7+j*.0713)%1); R=20+f*f*620; x,y=c[0]/2+math.cos(th)*R,c[1]/2+math.sin(th)*R; v=min(1,f*5)*(1-f*.4)*sm(u/.25); cv2.line(Lf,(int(x),int(y)),(int(x+math.cos(th)*(4+26*f)),int(y+math.sin(th)*(4+26*f))),(int(255*v),int(235*v),int(200*v)),1+int(f*2),cv2.LINE_AA)
        for j in range(9): f=((u*.95+j/9)%1); th=j*2.1+.6; R=60+f*f*1150; x_,y_=c[0]+math.cos(th)*R,c[1]+math.sin(th)*R; put(d,fA if j%2 else fB,x_,y_,(.18+f*1.0)*sm(u/.25),t*90+j*50,min(1,f*4)*.95*sm((math.hypot(x_-hd[0],y_-hd[1])-190)/80))
        fr=np.clip((np.maximum(np.abs(XX[::4,::4]/W-.5)*1.7,np.abs(YY[::4,::4]/H-.5)*2)-.70+.5*(NZ-.5))*2.6,0,.62)*sm(u/1.0); fr=cv2.resize((fr*255).astype(np.uint8),(W,H)); comp(d,np.full_like(d,(255,244,225)),fr)
    elif b==8:
        rim(d,a,(1,.8,.5),.45+.2*pu); pl=l+np.array([-6,-95.]); pr=r+np.array([10,-110.]); pl[0]=max(75,pl[0]); pr[0]=min(W-75,pr[0]); J=[]
        for j,(im,s0) in enumerate(((bR,.95),(gG,.5),(bB,.95))):
            c=(k+j*4/3)/2; n=int(c); f=c-n; A0,A1=(pl,pr) if (n+j)%2==0 else (pr,pl); hh=max(330,(pl[1]+pr[1])/2-(hd[1]-330))+45*j; pos=lambda q:(A0[0]+(A1[0]-A0[0])*q,A0[1]+(A1[1]-A0[1])*q-4*q*(1-q)*hh)
            J.append((f,im,pos(f),s0*back(u/.3),(c*180*(1 if j%2 else -1)) if im is gG else 14*math.sin(t*4+j),[pos(max(0,f-w)) for w in(.03,.06,.09)]))
        L2=np.zeros_like(Lf)
        for f,im,q,sc,ro,tr in J:
            for x,y in tr: cv2.circle(L2,(int(x/2),int(y/2)),3,(90,190,255),-1,cv2.LINE_AA)
            if .14<f<.86: put(d,im,*q,sc,ro)
        glow(d,L2,4,.6); comp(d,p,a)
        for f,im,q,sc,ro,tr in J:
            if not .14<f<.86: put(d,im,*q,sc,ro)
    elif b==9:
        rim(d,a,(1,.75,.4),.5+.25*pu); comp(d,p,a); g=np.random.default_rng(11).random((90,5))
        for x,y,c,w,s in g:
            yy=(y*1.2+u*(.25+.35*s))%1.15*H-60; xx=x*W+40*math.sin(u*3+w*6); f=abs(math.cos(u*(5+6*w)+s*6))
            if math.hypot(xx-hd[0],yy-hd[1])<230+120*u: continue
            cv2.ellipse(d,(int(xx),int(yy)),(int(6+8*s),max(1,int((6+8*s)*f))),w*180+u*160,0,360,[int(255*v) for v in COL[int(c*5)][::-1]],-1,cv2.LINE_AA)
        put(d,TN,540,1420,back((u-.1)/.4)*(1+.03*pu),1.5*math.sin(t*3))
    
    if not(b==4 and k>=4): snow(Lf,t,1,hd=hd); snow(Lf,t,2,hd=hd)
    glow(d,Lf,6,.8); return d
def frame(t,U):
    d=scene(t,U); b=min(9,int((t-T0)/(8*P)+1e-4)); e=t-HT[HT<=t+1e-4].max(); D=t>=B(2)-1e-4; z=1+(.028 if D else .010)*math.exp(-e/.09); s=0
    if D:
        u=t-B(b); z*=1+.10*math.exp(-u/.10); s=16*math.exp(-u/.16)+(7*math.exp(-e/.08) if b in(2,7,9) else 3*math.exp(-e/.08))
        z+=.012
    nxt=B(b+1)-t
    if 1<=b<9 and nxt<.11: q=1-nxt/.11; z*=1+.30*q*q
    if z>1.001: d=cv2.warpAffine(d,np.float32([[z,0,W/2*(1-z)+s*math.sin(t*71)],[0,z,H*.45*(1-z)+s*math.cos(t*83)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    zb=max(0,1-nxt/.11) if 1<=b<9 else 0; zb=max(zb,math.exp(-(t-B(b))/.05) if b>=2 else 0)
    if zb>.08:
        r=d.astype(np.uint16)
        for q in range(1,5): r+=cv2.warpAffine(d,cv2.getRotationMatrix2D((W/2,H*.45),0,1+.12*zb*q/4),(W,H),borderMode=cv2.BORDER_REFLECT_101)
        d=(r//5).astype(np.uint8)
    d=cv2.multiply(d,VG,scale=1/255.)
    if b>=2: f=(.95 if b==2 else .5)*math.exp(-(t-B(b))/(.13 if b==2 else .07)); d=cv2.addWeighted(d,1-f,np.full_like(d,255),f,0) if f>.012 else d
    return d
CT=DUR-1.0
if __name__=='__main__':
    c=cv2.VideoCapture('u.mp4')
    if sys.argv[1]=='-':
        ts=[float(x) for x in sys.argv[2:]] or [.8,2.5,2.98,3.4,4.4,5.4,5.8,6.6,7.3,8.3,8.7,9.6,10.9,11.6,12.4,13.1,13.9,14.5,15.6,16.8,17.4,18.6,19.7,20.2,21.0,22.3,23.1,23.9,24.8,25.9,26.4,27.0]; o=[]
        for t in ts: c.set(1,int(t*30+.02)); x=cv2.resize(frame(t,c.read()[1]),(270,480),interpolation=cv2.INTER_AREA); cv2.putText(x,'%.2f'%t,(5,20),0,.6,(0,0,255),2); o.append(x)
        while len(o)%8: o.append(o[0]*0)
        cv2.imwrite('st.jpg',np.vstack([np.hstack(o[i:i+8]) for i in range(0,len(o),8)]))

    else:   # render frames n0..n1 to a lossless-ish part
        n0,n1=int(sys.argv[2]),int(sys.argv[3]); c.set(1,int(n0/60*30+.02)); U=c.read()[1]; cur=int(n0/60*30+.02); C=M=None
        w=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p {sys.argv[1]}",shell=True,stdin=subprocess.PIPE)
        for n in range(n0,n1):
            t=n/60; k=min(849,int(t*30+.02))
            while cur<k: U=c.read()[1]; cur+=1
            f=frame(t,U)
            if t>CT:
                if C is None: C=endcard.card(f,W,H); M=endcard.mask(W,H)
                f=endcard.put(f,C,M,t,CT,DUR,fade=.6,text=.15,tdur=.35,off=.25)
            w.stdin.write(f[...,::-1].tobytes())
        w.stdin.close(); w.wait()
