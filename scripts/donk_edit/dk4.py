import sys,os,pickle; sys.path[:0]=['/home/claude/w5']
from lib import *
W=1080; H=1920; P=.446; K=lambda k:.01+P*k; N=lambda n:9.05+P*n; DUR=16.1; CARD0=14.72
# start, file, centre x, centre y, size (px of the source), upscale by model, [(time in shot, source time)...]
def lin(a,sp): return [(0,a),(10,a+10*sp)]
C1,C2,C3,C4=2.41,4.47,6.88,8.28
FIRE=5.50; KILLS=[N(0),N(2),N(3),N(5),N(6)]; KS=[3.13,15.39,19.37,21.47,31.10]; SEG=[C4,N(1),N(2.5),N(4),N(5.5),N(7)]
def kmap(j,pre,post): c,k,e=SEG[j],KILLS[j],SEG[j+1]; return [(0,KS[j]-pre),(k-c-.06,KS[j]-.07),(k-c,KS[j]),(k-c+.10,KS[j]+.07),(e-c,KS[j]+post),(e-c+2,KS[j]+post+.8)]
R=[(0,'s/intro',540,[(7.72,1130),(9.0,1150),(10.1,1210),(11.2,1210)],1078,0,[(0,7.72),(.45,8.45),(1.0,9.25),(C1,11.15),(9,18.)]),(C1,'s/intro',540,[(11.72,990),(12.0,1080),(12.45,1060),(12.72,910),(13.1,760),(13.4,670),(13.8,640)],1078,0,lin(11.80,.94)),
(C2,'s/intro',540,[(13.8,735),(15.0,735),(15.6,850),(16.1,930)],1078,0,[(0,13.80),(FIRE-C2,14.68),(9,14.68+9-FIRE+C2)]),(C3,'s/ace',540,730,1070,0,lin(16.97,.66)),
(SEG[0],'s/qw',565,935,720,0,kmap(0,.75,.30)),(SEG[1],'s/qw',565,935,720,0,kmap(1,.42,.16)),(SEG[2],'s/qw',565,935,720,0,kmap(2,.26,.22)),(SEG[3],'s/qw',565,935,720,0,kmap(3,.45,.13)),(SEG[4],'s/qw',545,952,610,0,kmap(4,.20,.26)),
(SEG[5],'s/ace',540,730,1070,0,lin(18.27,1.)),(N(9),'s/intro',540,[(15.9,1080),(16.5,1130),(17.2,1160)],1078,0,lin(16.02,.60))]
CT=[r[0] for r in R]+[DUR]; src=lambda i,u:float(np.interp(u,*zip(*R[i][6])))
def load():
    if os.path.exists('u4.pkl'): return pickle.load(open('u4.pkl','rb'))
    s=open('/home/claude/kn/up.py').read().split("from shots")[0]; G={}; av=sys.argv[:]; sys.argv=['x','']; exec(s,G); sys.argv=av; m,torch=G['m'],G['torch']; out=[]
    with torch.inference_mode():
        for i,r in enumerate(R):
            c=cv2.VideoCapture(r[1]+'.mp4'); f=c.get(5); a=int(r[6][0][1]*f+.5); c.set(1,a); n=int((src(i,CT[i+1]-CT[i]+.04)-r[6][0][1])*f)+3; z=[]
            for k in range(n):
                ok,x=c.read()
                if not ok: break
                h,w=x.shape[:2]; q=r[4]; x0=int(np.clip(r[2]-q/2,0,w-q)); cy=r[3] if not isinstance(r[3],list) else float(np.interp((a+k)/f,*zip(*r[3]))); y0=int(round(np.clip(cy-q/2,0,h-q))); x=x[y0:y0+q,x0:x0+q]; b=cv2.resize(x,(1120,1120),interpolation=cv2.INTER_LANCZOS4)
                if r[5]:
                    X=torch.from_numpy(cv2.resize(x,(400,400),interpolation=3)[...,::-1].copy()).permute(2,0,1)[None].float()/255
                    with torch.autocast('cpu',torch.bfloat16): Y=m(X.to(memory_format=torch.channels_last)).float()
                    b=cv2.addWeighted(cv2.resize((Y[0].clamp(0,1)*255).byte().permute(1,2,0).numpy()[...,::-1],(1120,1120),interpolation=3),.6,b,.4,0)
                z.append(cv2.imencode('.jpg',b,[1,96])[1])
            g=[cv2.resize(cv2.imdecode(a_,1),(64,64)).astype(int) for a_ in z]; print(i,r[1],a/f,len(z),'jumps',[round((a+k+1)/f,2) for k in range(len(g)-1) if abs(g[k+1]-g[k]).mean()>24],flush=True); out.append((z,f,a))
    pickle.dump(out,open('u4.pkl','wb')); return out
U=load()
DIS=cv2.DISOpticalFlow_create(1); YX=np.mgrid[0:1120,0:1120].astype(np.float32); cache={}
def dec(i,k):
    key=(i,k)
    if key not in cache:
        if len(cache)>6: cache.pop(next(iter(cache)))
        z=U[i][0]; cache[key]=cv2.imdecode(z[min(max(k,0),len(z)-1)],1)
    return cache[key]
def pick(i,ts):
    z,f,a=U[i]; x=max(0.,ts*f-a); k=int(x); w=x-k
    if w<.08 or k+1>=len(z) : return dec(i,k)
    if w>.92: return dec(i,k+1)
    A,B=dec(i,k),dec(i,k+1)
    if f>50: return A if w<.5 else B
    ga,gb=[cv2.cvtColor(cv2.resize(q,(560,560),interpolation=3),6) for q in(A,B)]; fl=cv2.resize(DIS.calc(ga,gb,None),(1120,1120))*2; bk=cv2.resize(DIS.calc(gb,ga,None),(1120,1120))*2
    a1=cv2.remap(A,YX[1]-fl[...,0]*w,YX[0]-fl[...,1]*w,1,borderMode=4); b1=cv2.remap(B,YX[1]-bk[...,0]*(1-w),YX[0]-bk[...,1]*(1-w),1,borderMode=4); return cv2.addWeighted(a1,1-w,b1,w,0)
V=np.arange(256)/255.; LC=np.clip(255*(.80*V+.20*(3*V**2-2*V**3)),0,255).astype(np.uint8)
xx=(np.arange(W)-540)/540.; RR=np.sqrt(xx[None]**2+xx[:,None]**2); VG=np.clip(1-.22*np.clip(RR-.6,0,1)**1.4,0,1).astype(np.float32)[...,None]
def base(t):
    i=max(j for j in range(len(R)) if CT[j]<=t+1e-4); u=t-CT[i]; L=CT[i+1]-CT[i]; q=u/L; G_=4<=i<=8; hit=[t-k for k in KILLS if t>=k]; h_=hit[-1] if G_ and hit else 9
    sp=(src(i,u+.008)-src(i,max(0,u-.008)))/(.016 if u>.008 else .008+u)
    if G_ and sp>1.3:
        f=np.zeros((1120,1120,3),np.float32)
        for w_ in np.linspace(-.014,.014,5): f+=pick(i,src(i,max(0,u+w_)))
        f=(f/5).astype(np.uint8)
    else: f=pick(i,src(i,u))
    z=1.0+.035*q; dx=dy=ro=0.; e=math.exp(-h_/.10)
    if i==2 and t>=FIRE: z+=.09*math.exp(-(t-FIRE)/.16); a=.012*math.exp(-(t-FIRE)/.14); dx,dy=a*math.sin(t*70),a*math.cos(t*61)
    if i==3: z=1.0+.10*q*q
    if i==4 and t<N(0): z=1.0+.16*(u/(N(0)-C4))**2.2
    if G_ and h_<9: k=1.25 if h_==t-KILLS[0] or i==8 else 1.; z=1.05+.20*k*e+.04*q; a=.026*k*math.exp(-h_/.12); dx,dy,ro=a*math.sin(t*78),a*math.cos(t*66),2.2*k*math.exp(-h_/.13)*math.sin(t*52)
    if i==9: z=1.02+.10*math.exp(-u/.10)+.04*q
    if i==10: z=1.01+.05*math.exp(-u/.14)+.05*q
    s=1080/1120*z; M=cv2.getRotationMatrix2D((560,560),ro,s); M[0,2]+=540-560+dx*W; M[1,2]+=540-560+dy*W
    f=cv2.warpAffine(f,M,(W,W),flags=cv2.INTER_LINEAR,borderMode=4)
    if 5<=i<=9 and u<.067: kn=int(150*(1-u/.067))|1; f=cv2.blur(f,(kn,1) if i%2 else (1,kn))
    o=int(round(20*(1-h_/.16))) if h_<.16 else 0
    if o>0: f=np.dstack([np.roll(f[...,0],-o,1),f[...,1],np.roll(f[...,2],o,1)])
    h=cv2.cvtColor(f,40); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=.80 if i==3 else 1.10 if G_ else 1.03); f=cv2.LUT(cv2.cvtColor(h,54),LC if not G_ else LC2); f=cv2.addWeighted(f,1.4 if G_ else 1.3,cv2.GaussianBlur(f,(0,0),1.5),-.4 if G_ else -.3,0)
    g=1.06
    if i==0: g*=1+.35*max(0,1-t/.8)
    if i==3: g=(1.0-.25*q)*min(1,.35+u/.25)*min(1,max(0,(L-u)/.16)); g*=1+.22*sum(math.exp(-(t-k)/.12) for k in HB if t>=k)
    if i==4 and t<N(0): g=.62+.44*(u/(N(0)-C4))
    f=np.clip(f*(g*VG),0,255).astype(np.uint8)
    fl=(.80 if h_==t-KILLS[0] else .38)*math.exp(-h_/.06) if h_<9 else .40*math.exp(-(t-FIRE)/.09) if i==2 and t>=FIRE else .30*math.exp(-u/.06) if i in(9,10) else 0
    return cv2.addWeighted(f,1-fl,np.full_like(f,255),fl,0) if fl>.012 else f
HB=[7.11,7.49,7.99]; LC2=np.clip(255*(.55*V+.45*(3*V**2-2*V**3))*1.06,0,255).astype(np.uint8)
C=Mk=None
def frame(t):
    global C,Mk
    f=np.zeros((H,W,3),np.uint8); f[420:1500]=base(t)
    if t>CARD0:
        if C is None: C=endcard.card(cv2.convertScaleAbs(cv2.resize(base(CARD0)[60:620,10:330],(W,W)),alpha=1.6),W,H); Mk=endcard.mask(W,H)
        f=endcard.put(f,C,Mk,t,CARD0,DUR,fade=.5,text=.12,tdur=.3,off=.25)
    return f
if __name__=='__main__':
    if sys.argv[1]=='-': sheet(frame,[x for i in range(len(R)) for x in np.linspace(CT[i]+.06,CT[i+1]-.05,4)],'c.jpg',150,267,13)
    else:
        w=writer(sys.argv[1],W,H,'v.wav',DUR)
        for n in range(int(DUR*F)): w.stdin.write(frame(n/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait(); print('ok')
