import sys,os,pickle; sys.path[:0]=['/home/claude/w5']
from lib import *
W=1080; H=1920; P=.446; K=lambda k:.01+P*k; N=lambda n:9.05+P*n; DUR=16.1; CARD0=15.05
# start, file, centre x, centre y, size (px of the source), upscale by model, [(time in shot, source time)...]
def lin(a,sp): return [(0,a),(10,a+10*sp)]
R=[(0,'s/f2',854,491,735,0,lin(.5,1.)),(K(7),'s/f2',826,560,1000,0,lin(59.44,.97)),(K(12),'r/r',288,503,554,1,lin(5.06,.75)),(7.25,'s/f4',384,360,700,1,lin(575.35,.8)),(8.17,'r/r',288,503,554,1,lin(6.60,.96)),
(N(0),'r/r',288,503,554,1,lin(7.47,1.)),(N(3),'s/f2',960,540,1060,0,[(0,53.39),(2*P,54.28),(4*P,54.98),(6*P,56.05),(7*P,56.55),(9*P,57.4)]),(N(10),'s/ace',540,730,1070,0,lin(18.36,1.)),(N(12),'s/au2',560,600,1060,0,[(0,1.5),(10,1.6)])]
CT=[r[0] for r in R]+[DUR]; src=lambda i,u:float(np.interp(u,*zip(*R[i][6])))
def load():
    if os.path.exists('u2.pkl'): return pickle.load(open('u2.pkl','rb'))
    s=open('/home/claude/kn/up.py').read().split("from shots")[0]; G={}; av=sys.argv[:]; sys.argv=['x','']; exec(s,G); sys.argv=av; m,torch=G['m'],G['torch']; out=[]
    with torch.inference_mode():
        for i,r in enumerate(R):
            c=cv2.VideoCapture(r[1]+'.mp4'); f=c.get(5); a=int(r[6][0][1]*f+.5); c.set(1,a); n=int((src(i,CT[i+1]-CT[i]+.04)-r[6][0][1])*f)+3; z=[]
            for k in range(n):
                ok,x=c.read()
                if not ok: break
                h,w=x.shape[:2]; q=r[4]; x0=int(np.clip(r[2]-q/2,0,w-q)); y0=int(np.clip(r[3]-q/2,0,h-q)); x=x[y0:y0+q,x0:x0+q]; b=cv2.resize(x,(1120,1120),interpolation=cv2.INTER_LANCZOS4)
                if r[5]:
                    X=torch.from_numpy(cv2.resize(x,(400,400),interpolation=3)[...,::-1].copy()).permute(2,0,1)[None].float()/255
                    with torch.autocast('cpu',torch.bfloat16): Y=m(X.to(memory_format=torch.channels_last)).float()
                    b=cv2.addWeighted(cv2.resize((Y[0].clamp(0,1)*255).byte().permute(1,2,0).numpy()[...,::-1],(1120,1120),interpolation=3),.6,b,.4,0)
                z.append(cv2.imencode('.jpg',b,[1,96])[1])
            g=[cv2.resize(cv2.imdecode(a_,1),(64,64)).astype(int) for a_ in z]; print(i,r[1],a/f,len(z),'jumps',[round((a+k+1)/f,2) for k in range(len(g)-1) if abs(g[k+1]-g[k]).mean()>24],flush=True); out.append((z,f,a))
    pickle.dump(out,open('u2.pkl','wb')); return out
U=load(); DIS=cv2.DISOpticalFlow_create(1); YX=np.mgrid[0:1120,0:1120].astype(np.float32); cache={}
def dec(i,k):
    key=(i,k)
    if key not in cache:
        if len(cache)>6: cache.pop(next(iter(cache)))
        z=U[i][0]; cache[key]=cv2.imdecode(z[min(max(k,0),len(z)-1)],1)
    return cache[key]
def pick(i,ts):
    z,f,a=U[i]; x=max(0.,ts*f-a); k=int(x); w=x-k
    if w<.08 or k+1>=len(z) or i==8: return dec(i,k)
    if w>.92: return dec(i,k+1)
    A,B=dec(i,k),dec(i,k+1)
    if f>50: return A if w<.5 else B
    ga,gb=[cv2.cvtColor(cv2.resize(q,(560,560),interpolation=3),6) for q in(A,B)]; fl=cv2.resize(DIS.calc(ga,gb,None),(1120,1120))*2; bk=cv2.resize(DIS.calc(gb,ga,None),(1120,1120))*2
    a1=cv2.remap(A,YX[1]-fl[...,0]*w,YX[0]-fl[...,1]*w,1,borderMode=4); b1=cv2.remap(B,YX[1]-bk[...,0]*(1-w),YX[0]-bk[...,1]*(1-w),1,borderMode=4); return cv2.addWeighted(a1,1-w,b1,w,0)
V=np.arange(256)/255.; LC=np.clip(255*(.80*V+.20*(3*V**2-2*V**3)),0,255).astype(np.uint8)
xx=(np.arange(W)-540)/540.; RR=np.sqrt(xx[None]**2+xx[:,None]**2); VG=np.clip(1-.22*np.clip(RR-.6,0,1)**1.4,0,1).astype(np.float32)[...,None]
SAT=[1.0,.92,1.06,.7,1.0,1.06,.95,1.0,.95]; GA=[1.25,1.0,1.06,.95,1.0,1.0,.94,1.04,1.0]; KILL=[2*P,4*P,6*P]
def base(t):
    i=max(j for j in range(len(R)) if CT[j]<=t+1e-4); u=t-CT[i]; L=CT[i+1]-CT[i]; f=pick(i,src(i,u)); q=u/L
    z=[1.0+.07*q,1.0+.05*q,1.0+.05*q,1.02+.06*q,1.0+.05*q**2,1.0+.10*math.exp(-u/.22)+.03*q,1.0+.03*q+sum(.05*math.exp(-(u-k)/.11) for k in KILL if u>=k),1.0+.05*q,1.03+.07*q][i]
    s=1080/1120*z; f=cv2.warpAffine(f,np.float32([[s,0,540-560*s],[0,s,540-560*s]]),(W,W),flags=cv2.INTER_LINEAR,borderMode=4)
    h=cv2.cvtColor(f,40); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=SAT[i]); f=cv2.LUT(cv2.cvtColor(h,54),LC); f=cv2.addWeighted(f,1.35,cv2.GaussianBlur(f,(0,0),1.5),-.35,0)
    g=GA[i]
    if t<.3: g*=(t/.3)**.7
    if i==3: g*=min(1,u/.10)*min(1,max(0,(L-u)/.28))
    if i==4: g*=min(1,.25+.75*u/.35)
    if i==7 and L-u<.12: g*=max(0,(L-u)/.12)
    if i==8: g*=min(1,u/.16)
    f=np.clip(f*(g*VG),0,255).astype(np.uint8)
    e=.45*math.exp(-u/.09) if i==5 else 0
    return cv2.addWeighted(f,1-e,np.full_like(f,255),e,0) if e>.012 else f
C=Mk=None
def frame(t):
    global C,Mk
    f=np.zeros((H,W,3),np.uint8); f[420:1500]=base(t)
    if t>CARD0:
        if C is None: C=endcard.card(cv2.convertScaleAbs(cv2.resize(base(CARD0)[60:620,10:330],(W,W)),alpha=1.6),W,H); Mk=endcard.mask(W,H)
        f=endcard.put(f,C,Mk,t,CARD0,DUR,fade=.5,text=.12,tdur=.3,off=.25)
    return f
if __name__=='__main__':
    if sys.argv[1]=='-': sheet(frame,[x for i in range(len(R)) for x in np.linspace(CT[i]+.06,CT[i+1]-.05,7 if i==6 else 4)],'c.jpg',150,267,13)
    else:
        w=writer(sys.argv[1],W,H,'v.wav',DUR)
        for n in range(int(DUR*F)): w.stdin.write(frame(n/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait(); print('ok')
