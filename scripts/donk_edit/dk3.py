import sys,os,pickle; sys.path[:0]=['/home/claude/w5']
from lib import *
W=1080; H=1920; P=.446; K=lambda k:.01+P*k; N=lambda n:9.05+P*n; DUR=16.1; CARD0=14.75
# start, file, centre x, centre y, size (px of the source), upscale by model, [(time in shot, source time)...]
def lin(a,sp): return [(0,a),(10,a+10*sp)]
C1,C2,C3,C4,C5,C6,C7,C8,C9=2.41,4.47,6.88,8.28,N(3),N(6),12.33,12.84,13.50
FIRE=5.50
R=[(0,'s/intro',540,[(7.72,1130),(9.0,1150),(10.1,1210),(11.2,1210)],1078,0,[(0,7.72),(.45,8.45),(1.0,9.25),(C1,11.15),(9,18.)]),(C1,'s/intro',540,[(11.72,990),(12.0,1080),(12.45,1060),(12.72,910),(13.1,760),(13.4,670),(13.8,640)],1078,0,lin(11.80,.94)),(C2,'s/intro',540,[(13.8,735),(15.0,735),(15.6,850),(16.1,930)],1078,0,[(0,13.80),(FIRE-C2,14.68),(9,14.68+9-FIRE+C2)]),
(C3,'s/d2',1200,540,1078,0,lin(23.72,.95)),(C4,'s/f2',960,540,1060,0,[(0,53.52),(N(0)-C4,54.27),(N(2)-C4,54.97),(5,58.2)]),(C5,'s/f2',960,500,900,0,[(0,68.98),(.45,69.20),(1.34,69.62),(5,71)]),
(C6,'s/ace',540,730,1070,0,lin(18.27,1.)),(C7,'s/f2',1010,480,930,0,lin(179.62,.5)),(C8,'s/f4',640,355,640,1,lin(570.0,.5)),(C9,'s/au2',560,600,1060,0,[(0,1.5),(10,1.6)])]
CT=[r[0] for r in R]+[DUR]; src=lambda i,u:float(np.interp(u,*zip(*R[i][6])))
def load():
    if os.path.exists('u3.pkl'): return pickle.load(open('u3.pkl','rb'))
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
    pickle.dump(out,open('u3.pkl','wb')); return out
U=load()
def matte():
    if os.path.exists('m3.npy'): return np.load('m3.npy')
    import onnxruntime as ort
    o_=ort.InferenceSession('/home/claude/w4/rvm.onnx',providers=['CPUExecutionProvider']); r=[np.zeros((1,1,1,1),np.float32)]*4; A=[]
    for z in U[3][0]:
        x=cv2.cvtColor(cv2.resize(cv2.imdecode(z,1),(576,576),interpolation=3),4).transpose(2,0,1)[None].astype(np.float32)/255
        o=o_.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.6],np.float32)}); r=o[2:6]; A.append((o[1][0,0]*255).astype(np.uint8))
    np.save('m3.npy',np.stack(A)); return np.stack(A)
MT=matte()
from PIL import Image,ImageDraw,ImageFont
def strip():
    f=ImageFont.truetype(endcard.FB,330); m=Image.new('L',(4200,420)); d=ImageDraw.Draw(m); x=0
    while x<4200: d.text((x,10),'DONK',font=f,fill=255); x+=int(d.textlength('DONK',font=f)+70)
    return np.array(m).astype(np.float32)/255, int(d.textlength('DONK',font=f)+70)
ST,SW=strip()
BG=np.zeros((1080,1080,3),np.float32); gx=np.linspace(0,1,1080)[None,:,None]; gy=np.linspace(0,1,1080)[:,None,None]; BG[:]=np.float32([214,226,242])*(1-gx)+np.float32([226,222,226])*gx; BG-=np.float32([70,34,0])*np.clip(1-gx*1.7-.35*gy,0,1); BG+=14*np.sin((gx*3+gy*2)*3.1)
def donkcard(u,L):
    z,f,a=U[3]; k=min(len(z)-1,int(u*f+.02)); p=dec(3,k); al=cv2.resize(MT[k],(1120,1120),interpolation=cv2.INTER_CUBIC); al=np.clip((al.astype(np.float32)-20)/215,0,1)
    o=BG.copy()
    for y,v,ph in((40,300,.1),(400,-300,.45),(740,300,.8)):
        x=int(SW*ph+u*v)%SW; t=ST[:,x:x+1080,None]*(.95 if y<100 else .95); o[y:y+340]=o[y:y+340]*(1-t[40:380])+np.float32([34,30,32])*t[40:380]
    q=.86+.03*u/L; M=np.float32([[q,0,1084-1120*q],[0,q,1082-1120*q]]); p=cv2.warpAffine(p,M,(1080,1080),flags=1); al=cv2.warpAffine(al,M,(1080,1080),flags=1)
    sh=cv2.GaussianBlur(np.roll(al,14,1),(0,0),16)[...,None]*.28; o=o*(1-sh); p=p.astype(np.float32)*np.float32([.94,1.,1.07])*1.06; al=al[...,None]; o=o*(1-al)+p*al
    return np.clip(o,0,255).astype(np.uint8)

DIS=cv2.DISOpticalFlow_create(1); YX=np.mgrid[0:1120,0:1120].astype(np.float32); cache={}
def dec(i,k):
    key=(i,k)
    if key not in cache:
        if len(cache)>6: cache.pop(next(iter(cache)))
        z=U[i][0]; cache[key]=cv2.imdecode(z[min(max(k,0),len(z)-1)],1)
    return cache[key]
def pick(i,ts):
    z,f,a=U[i]; x=max(0.,ts*f-a); k=int(x); w=x-k
    if w<.08 or k+1>=len(z) or i==9: return dec(i,k)
    if w>.92: return dec(i,k+1)
    A,B=dec(i,k),dec(i,k+1)
    if f>50: return A if w<.5 else B
    ga,gb=[cv2.cvtColor(cv2.resize(q,(560,560),interpolation=3),6) for q in(A,B)]; fl=cv2.resize(DIS.calc(ga,gb,None),(1120,1120))*2; bk=cv2.resize(DIS.calc(gb,ga,None),(1120,1120))*2
    a1=cv2.remap(A,YX[1]-fl[...,0]*w,YX[0]-fl[...,1]*w,1,borderMode=4); b1=cv2.remap(B,YX[1]-bk[...,0]*(1-w),YX[0]-bk[...,1]*(1-w),1,borderMode=4); return cv2.addWeighted(a1,1-w,b1,w,0)
V=np.arange(256)/255.; LC=np.clip(255*(.80*V+.20*(3*V**2-2*V**3)),0,255).astype(np.uint8)
xx=(np.arange(W)-540)/540.; RR=np.sqrt(xx[None]**2+xx[:,None]**2); VG=np.clip(1-.22*np.clip(RR-.6,0,1)**1.4,0,1).astype(np.float32)[...,None]
SAT=[1.0,1.02,1.05,1.0,.96,.92,1.0,.95,1.0,.95]; GA=[1.08,1.0,1.0,1.0,.95,.95,1.04,1.06,1.0,1.0]
def base(t):
    i=max(j for j in range(len(R)) if CT[j]<=t+1e-4); u=t-CT[i]; L=CT[i+1]-CT[i]; q=u/L
    f=cv2.resize(donkcard(u,L),(1120,1120),interpolation=1) if i==3 else pick(i,src(i,u))
    z=1.0+.035*q
    if i==4: z+=sum(.045*math.exp(-(t-k)/.11) for k in(N(0),N(2)) if t>=k)
    if i in(7,8,9): z=1.02+.06*q
    s=1080/1120*z; f=cv2.warpAffine(f,np.float32([[s,0,540-560*s],[0,s,540-560*s]]),(W,W),flags=cv2.INTER_LINEAR,borderMode=4)
    if i!=3: h=cv2.cvtColor(f,40); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=SAT[i]); f=cv2.LUT(cv2.cvtColor(h,54),LC); f=cv2.addWeighted(f,1.3,cv2.GaussianBlur(f,(0,0),1.5),-.3,0)
    g=GA[i]
    if i==0: g*=1+.35*max(0,1-t/.8)
    if i==7 and L-u<.13: g*=max(0,(L-u)/.13)
    if i==8: g*=min(1,u/.10)*min(1,max(0,(L-u)/.12))
    if i==9: g*=min(1,u/.16)
    return np.clip(f*(g*(VG if i!=3 else 1)),0,255).astype(np.uint8)
C=Mk=None
def frame(t):
    global C,Mk
    f=np.zeros((H,W,3),np.uint8); f[420:1500]=base(t)
    if t>CARD0:
        if C is None: C=endcard.card(cv2.convertScaleAbs(cv2.resize(base(CARD0)[60:620,10:330],(W,W)),alpha=1.6),W,H); Mk=endcard.mask(W,H)
        f=endcard.put(f,C,Mk,t,CARD0,DUR,fade=.5,text=.12,tdur=.3,off=.25)
    return f
if __name__=='__main__':
    if sys.argv[1]=='-': sheet(frame,[x for i in range(len(R)) for x in np.linspace(CT[i]+.06,CT[i+1]-.05,7 if i==4 else 4)],'c.jpg',150,267,13)
    else:
        w=writer(sys.argv[1],W,H,'v.wav',DUR)
        for n in range(int(DUR*F)): w.stdin.write(frame(n/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait(); print('ok')
