import ed; from ed import *; import pickle
U=pickle.load(open('u.pkl','rb')); POST=14
g=lambda i,k:cv2.imdecode(U[i][min(max(0,k),len(U[i])-1)],1)
xx=(np.arange(W)-540)/540.; RR=np.sqrt(xx[None]**2+xx[:,None]**2); VG=np.clip(1-.42*np.clip(RR-.55,0,1)**1.4,0,1).astype(np.float32)[...,None]; VD=np.clip(1.05-.95*RR,0,1).astype(np.float32)[...,None]
xs=np.arange(256)/255.; CON=np.clip(255*(1/(1+np.exp(-7.5*(xs**.85-.44)))-.036)/.93,0,255).astype(np.uint8)
STRONG={0,2,6,7,11,13,16,18,20,25}
def bw(f):
    h=cv2.cvtColor(f,40); H,S=h[...,0].astype(np.float32),h[...,1].astype(np.float32); d=np.minimum(H,180-H)
    m=np.clip((9-d)/3,0,1)*np.clip((S-135)/35,0,1); m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
    y=cv2.LUT(cv2.cvtColor(f,6),CON)[...,None].astype(np.float32); r=f.astype(np.float32)*np.float32([.55,.6,1.35]); return np.clip(y*(1-m)+r*m,0,255).astype(np.uint8)
def base(t):
    i=max(j for j in range(len(R)) if CT[j]<=t+1e-4); u=t-CT[i]; L=CT[i+1]-CT[i]; post=i>=POST; n=round((CT[i]-D0)/P)
    su=u+(.10*(1-math.exp(-u/.10)) if post else 0)
    if i==len(R)-1: su=u*.95
    f=g(i,int(su*30+.02)); e=math.exp(-u/.085); k=1.0 if n in STRONG else .6
    if post: z=1.02+.17*k*e+.05*u/L; a=.020*k*math.exp(-u/.11); dx,dy,ro=a*math.sin(t*75),a*math.cos(t*63),1.6*k*math.exp(-u/.12)*math.sin(t*50)*(1 if i%2 else -1)
    else: z=1.0+.05*min(u,1.6)/1.0*.8+.05*e; dx=dy=ro=0
    if i==14: z+=.10*math.exp(-u/.25)
    s=1080/1200*z; M=cv2.getRotationMatrix2D((600,600),ro,s); M[0,2]+=540-600+dx*W; M[1,2]+=540-600+dy*W
    f=cv2.warpAffine(f,M,(W,W),flags=cv2.INTER_LINEAR if s>.95 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101)
    if post and i>14 and u<.067:                                    # whip into the shot
        q=1-u/.067; kn=int(130*q)|1; f=cv2.blur(f,(kn,1) if i%2 else (1,kn))
    elif not post and 0<i<POST-4 and u<.067: kn=int(60*(1-u/.067))|1; f=cv2.blur(f,(kn,1))
    if post and u<.14:                                              # rgb split
        o=int(round(16*k*(1-u/.14))); f=np.dstack([np.roll(f[...,0],-o,1),f[...,1],np.roll(f[...,2],o,1)]) if o else f
    if not post:
        h=cv2.cvtColor(f,40); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.08); f=cv2.cvtColor(h,54); x=f.astype(np.float32)*1.12
        if 10.49<=t<12.33: b=(t-10.49)%.9; gy=cv2.cvtColor(f,6)[...,None].astype(np.float32); x=x*.45+gy*np.float32([.50,.58,.72]); x=x*(.25+.75*VD)*(.72+.38*math.exp(-b/.16)+.25*math.exp(-max(0,b-.24)/.16)*(b>.24))
        else: x*=VG
        if t<.25: x*=t/.25
        if i==9 and u>1.55: x*=max(0,1-(u-1.55)/.33)
        f=np.clip(x,0,255).astype(np.uint8)
    else:
        if i==14: q=min(1,max(0,(u-.34)/.06)); f=cv2.addWeighted(f,1-q,bw(f),q,0) if q else f
        else: f=bw(cv2.convertScaleAbs(f,alpha=.80 if 15<=i<=17 else 1))
        f=np.clip(f*VG,0,255).astype(np.uint8)
    fl=(.95 if i==14 else .5 if n in STRONG else .22)*math.exp(-u/(.12 if i==14 else .055)) if post else (.55*math.exp(-u/.07) if i==13 else .16*math.exp(-u/.05) if 0<i<11 else 0)
    return cv2.addWeighted(f,1-fl,np.full_like(f,255),fl,0) if fl>.012 else f
C=Mk=None
def frame(t):
    global C,Mk
    f=base(t)
    if t>CARD0:
        if C is None: C=endcard.card(base(CARD0)); Mk=endcard.mask()
        f=endcard.put(f,C,Mk,t,CARD0,DUR,fade=.45,text=.1,tdur=.3,off=.25)
    return f
if __name__=='__main__':
    if sys.argv[1]=="-": sheet(frame,[CT[i]+d for i in range(14,len(R)) for d in (.1,.34)],"c.jpg",260,260,8)
    else:
        w=writer(sys.argv[1],W,W,'v.wav',DUR)
        for n in range(int(DUR*F)): w.stdin.write(frame(n/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait(); print('ok')
