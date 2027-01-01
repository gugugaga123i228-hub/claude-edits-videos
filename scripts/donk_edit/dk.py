import sys,os,pickle; sys.path[:0]=['/home/claude/w5']
from lib import *
W=1080; P=.446; K=lambda k:.01+P*k; N=lambda n:9.05+P*n; DUR=16.1; CARD0=15.0
# start, source, source time, centre x, centre y, size (part of height), speed, kind i=intro q=quiet k=frag r=real
R=[(0,'f2',.5,.445,.455,.68,1.0,'i'),(K(4),'f2',177.1,.5,.445,.86,.9,'i'),(K(7),'f2',59.55,.43,.52,.93,1.0,'i'),(K(10),'f2',191.0,.53,.5,.97,1.0,'i'),(K(12),'f2',11.55,.5,.47,.80,1.0,'k'),(K(13),'f4',558.45,.34,.5,.97,.9,'i'),(7.25,'f4',575.35,.30,.5,.97,.72,'q'),
(N(0),'f2',69.03,.47,.46,.84,.95,'k'),(N(1),'f3',377.35,.62,.55,.80,1.0,'r'),(N(2),'f2',125.42,.5,.47,.80,1.0,'k'),(N(3),'f2',19.55,.60,.47,.90,1.0,'r'),(N(4),'f1',6.46,.5,.46,.76,1.0,'k'),(N(5),'f4',484.05,.60,.5,.90,1.0,'r'),
(N(6),'f1',63.02,.5,.46,.76,.9,'k'),(N(7),'f2',192.62,.55,.5,.95,1.0,'r'),(N(8),'f1',22.84,.5,.46,.76,1.0,'k'),(N(9),'f2',123.35,.60,.5,.97,1.0,'r'),(N(10),'f1',8.95,.5,.46,.76,1.0,'k'),(N(11),'f3',562.35,.52,.5,.93,1.0,'r'),(N(12),'f4',569.9,.5,.5,.90,1.0,'r'),(N(13),'f4',572.45,.42,.5,.97,.75,'r')]
CT=[r[0] for r in R]+[DUR]
def load():
    if os.path.exists('u.pkl'): return pickle.load(open('u.pkl','rb'))
    src=open('/home/claude/kn/up.py').read().split("from shots")[0]; G={}; av=sys.argv[:]; sys.argv=['x','']; exec(src,G); sys.argv=av; m,torch=G['m'],G['torch']; out=[]
    with torch.inference_mode():
        for i,r in enumerate(R):
            c=cv2.VideoCapture('s/%s.mp4'%r[1]); f=c.get(5); c.set(1,int(round(r[2]*f))); L=min(CT[i+1]-CT[i],1.9)*r[6]+.22; st=2 if r[1] in('f3','f4') else 1; z=[]; fl=[]
            for k in range(int(L*f)+2):
                ok,x=c.read()
                if not ok: break
                if k%st: continue
                h,w=x.shape[:2]; s=r[5]*h; x0=int(np.clip(r[3]*w-s/2,0,w-s)); y0=int(np.clip(r[4]*h-s/2,0,h-s)); x=x[y0:y0+int(s),x0:x0+int(s)]; b=cv2.resize(x,(1180,1180),interpolation=cv2.INTER_LANCZOS4)
                if st==2:
                    X=torch.from_numpy(cv2.resize(x,(352,352),interpolation=3)[...,::-1].copy()).permute(2,0,1)[None].float()/255
                    with torch.autocast('cpu',torch.bfloat16): Y=m(X.to(memory_format=torch.channels_last)).float()
                    Y=cv2.resize((Y[0].clamp(0,1)*255).byte().permute(1,2,0).numpy()[...,::-1],(1180,1180),interpolation=3); b=cv2.addWeighted(Y,.5,b,.5,0)
                z.append(cv2.imencode('.jpg',b,[1,95])[1])
            q=[cv2.resize(cv2.imdecode(a,1),(64,64)).astype(int) for a in z]; j=[round((n+1)*st/f,2) for n in range(len(q)-1) if abs(q[n+1]-q[n]).mean()>28]
            print(i,r[1:3],len(z),'need',round((CT[i+1]-CT[i])*r[6],2),'jumps',j,flush=True); out.append((z,f/st))
    pickle.dump(out,open('u.pkl','wb')); return out
U=load()
xx=(np.arange(W)-540)/540.; RR=np.sqrt(xx[None]**2+xx[:,None]**2); VG=np.clip(1-.40*np.clip(RR-.5,0,1)**1.4,0,1).astype(np.float32)[...,None]
V=np.arange(256)/255.; LC=np.clip(255*(.72*V+.28*(3*V**2-2*V**3)),0,255).astype(np.uint8); HITS=[7.49,7.99,8.38]; STR={0,2,4,6,8,10,12,13}
def grade(f,kd,u):
    h=cv2.cvtColor(f,40); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha={'i':.72,'q':.55,'k':.92,'r':.98}[kd]); f=cv2.LUT(cv2.cvtColor(h,54),LC).astype(np.float32)
    l=f.mean(2,keepdims=True)/255; f+=(1-l)*np.float32([13,3,-7])+l*np.float32([-5,2,9]); f=np.clip(f*{'i':.98,'q':.80,'k':.94,'r':1.0}[kd]*VG,0,255).astype(np.uint8)
    s=cv2.resize(f,(270,270),interpolation=3); s=cv2.GaussianBlur(cv2.subtract(s,(135,135,135,0)),(0,0),12); f=cv2.add(f,cv2.convertScaleAbs(cv2.resize(s,(W,W)),alpha=.55))
    return cv2.addWeighted(f,1.45,cv2.GaussianBlur(f,(0,0),1.6),-.45,0)
def base(t):
    i=max(j for j in range(len(R)) if CT[j]<=t+1e-4); r=R[i]; u=t-CT[i]; L=CT[i+1]-CT[i]; n=i-7; post=n>=0; z,fr=U[i]
    a=.075 if post else 0; su=(u+a*(1-math.exp(-u/.07)))*r[6]; f=cv2.imdecode(z[min(len(z)-1,int(su*fr+.02))],1)
    k=1. if n in STR else .7; e=math.exp(-u/.085)
    if post: zo=1.01+.17*k*e+.06*u/L; A=.020*k*math.exp(-u/.10); dx,dy,ro=A*math.sin(t*75),A*math.cos(t*63),1.8*k*math.exp(-u/.11)*math.sin(t*50)*(1 if i%2 else -1)
    else: zo=1.0+.055*u/max(L,1.)+.07*e*(i>0); dx=dy=ro=0
    if r[7]=='q': zo+=.10*(u/L)**3+sum(.035*math.exp(-(t-h)/.09) for h in HITS if t>=h)
    s=1080/1180*zo; M=cv2.getRotationMatrix2D((590,590),ro,s); M[0,2]+=540-590+dx*W; M[1,2]+=540-590+dy*W
    f=cv2.warpAffine(f,M,(W,W),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    if i and u<.067 and i!=7: kn=int((130 if post else 90)*(1-u/.067))|1; f=cv2.blur(f,(kn,1) if i%2 else (1,kn))
    o=int(round((18*k if post else 9)*(1-u/.14))) if u<.14 and i else 0
    if o>0: f=np.dstack([np.roll(f[...,0],-o,1),f[...,1],np.roll(f[...,2],o,1)])
    f=grade(f,r[7],u)
    if t<.3: f=cv2.convertScaleAbs(f,alpha=t/.3)
    if r[7]=='q':
        q=.62+.38*sum(math.exp(-(t-h)/.16) for h in HITS if t>=h); q*=1 if t<8.72 else max(0,1-(t-8.72)/.22); f=cv2.convertScaleAbs(f,alpha=min(1.1,q if t>7.49 else .9-.28*u/.24))
    fl=((.95 if i==7 else .42 if n in STR else .24)*math.exp(-u/(.10 if i==7 else .05))) if post else (.22*math.exp(-u/.05) if i else 0)
    return cv2.addWeighted(f,1-fl,np.full_like(f,255),fl,0) if fl>.012 else f
C=Mk=None
def frame(t):
    global C,Mk
    f=base(t)
    if t>CARD0:
        if C is None: C=endcard.card(base(CARD0)); Mk=endcard.mask()
        f=endcard.put(f,C,Mk,t,CARD0,DUR,fade=.5,text=.12,tdur=.3,off=.25)
    return f
if __name__=='__main__':
    if sys.argv[1]=='-': sheet(frame,[x for i in range(len(R)) for x in ([CT[i]+.12,CT[i]+(CT[i+1]-CT[i])*.5,CT[i+1]-.05] if i<7 else [CT[i]+.07,CT[i]+.2,CT[i]+.38])]+[15.3,15.6],'c.jpg',208,208,9)
    else:
        w=writer(sys.argv[1],W,W,'v.wav',DUR)
        for n in range(int(DUR*F)): w.stdin.write(frame(n/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait(); print('ok')
