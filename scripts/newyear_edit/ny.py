from lib import *; import art
W=1080; P=.35725; T0=.025; B=lambda n:T0+8*P*n; DUR=18.5; CARD0=17.35
A=np.load('/home/claude/w4/matte.npy'); OFF=[0,3,4,5,6]
# background: src,time,crop x,crop y,zoom | boy: source time, centre x, scale (1 = 1080x1920 fits width), top of the head y, flip
R=[('gbc',16.7,.50,.5,1.0, 9.0,.50,.80,.20,0),('boc',13.3,.74,.46,1.28, 12.0,.24,.95,.18,0),('boc',15.7,.36,.46,1.28, 14.6,.74,.95,.16,1),('boc',18.1,.60,.46,1.28, 17.6,.42,.95,.16,0),('boc',20.5,.42,.46,1.28, 20.3,.66,1.0,.14,0),
('boc',28.1,.50,.46,1.28, 22.95,.19,.56,.40,0),('boc',55.75,.62,.46,1.28, 12.6,.26,.95,.18,1),('boc',57.0,.42,.46,1.28, 9.4,.74,.95,.18,0),('boc',57.9,.50,.46,1.28, 18.4,.24,.90,.22,0),('gbc',36.4,.50,.5,1.0, 14.35,.50,.72,.22,0),
('boc',77.1,.50,.46,1.28, 6.0,.50,.62,.36,0),('gbc',22.0,.32,.5,1.0, 20.2,.74,.95,.18,1),('gbc',26.6,.45,.5,1.0, 24.2,.78,.95,.18,0),('gbc',28.6,.66,.5,1.0, 15.6,.26,.95,.18,0),('gbc',32.1,.50,.5,1.0, 9.8,.47,.62,.32,0),
('gbc',43.95,.50,.5,1.0, 17.3,.50,.62,.34,0),('boc',70.2,.55,.46,1.28, 11.7,.28,1.0,.14,0),('boc',73.4,.66,.46,1.28, 23.6,.28,.72,.28,0),('gbc',50.0,.52,.5,1.0, 16.0,.80,.9,.22,0),('gbc',73.4,.55,.5,1.0, 21.0,.40,.85,.20,0),
('gbc',75.6,.50,.5,1.0, 14.9,.30,.80,.24,0),('gbc',81.1,.55,.5,1.0, 20.5,.24,.95,.18,1),('gbc',87.85,.50,.5,1.0, 13.0,.80,.9,.26,0),('boc',58.62,.52,.46,1.28, 24.4,.50,.62,.34,0),('gbc',88.8,.50,.5,1.0, 9.6,.50,.80,.22,0)]
CT=[B(1+i//5)+P*OFF[i%5] for i in range(len(R))]+[DUR]; S=Src(); CL=[S.load(r[0],r[1],min(CT[i+1]-CT[i],1.15)+.05) for i,r in enumerate(R)]
v=cv2.VideoCapture('/home/claude/w4/u.mp4'); need=set(); tb=lambda i,t:min(849,int((R[i][5]+(t-CT[i]))*30+.02))
for i in range(len(R)):
    for k in range(tb(i,CT[i]),tb(i,min(CT[i+1],CT[i]+1.4))+2): need.add(min(849,k))
need|=set(range(0,88)); U={}; n=0
while 1:
    ok=v.grab()
    if not ok: break
    if n in need: U[n]=cv2.imencode('.jpg',v.retrieve()[1],[1,95])[1]
    n+=1
g=lambda k:cv2.imdecode(U[k if k in U else max(q for q in U if q<=k)],1)
LUT=np.clip(255*(np.arange(256)/255.)**.60*1.05,0,255).astype(np.uint8); CA=np.clip((np.arange(256)-55)*255/160.,0,255).astype(np.uint8)
HY=[]
for i in range(len(R)): a=A[tb(i,CT[i]+.1)]; rows=np.where((a>128).sum(1)>12)[0]; xs=np.where((a[:700]>128).sum(0)>25)[0]; HY.append((rows[0]*1.875,(xs[0]+xs[-1])/2*1.875))
RN=np.random.default_rng(3).random((70,4)); TN=art.text(['З Новим роком!'],108,1080,[(0,1,.97,.75),(.5,1,.8,.3),(1,.95,.5,.12)],(.25,.03,.12,1),22)
def snow(d,t):
    L=np.zeros((540,540,3),np.uint8)
    for x,y,a,b in RN: X=(x*580+20*math.sin(t*1.4+a*6))%580-20;Y=(y*580+t*(90+150*a))%580-20;q=int(150+90*b); cv2.circle(L,(int(X*8),int(Y*8)),int((1.2+2.6*b*b)*8),(q,q,q),-1,cv2.LINE_AA,3)
    return cv2.add(d,cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(L,(0,0),.8),(W,W)),alpha=.75))
def base(t):
    if t<CT[0]-1e-4:
        f=g(int(t*30+.02)); f=cv2.LUT(f,np.clip(255*(np.arange(256)/255.)**.82,0,255).astype(np.uint8)); y0=int(230-60*t/2.9); q=1-max(0,(t-2.55)/.32); f=f[y0:y0+1080]
        if q<1: z=1+.5*(1-q)**2; f=cv2.warpAffine(f,cv2.getRotationMatrix2D((540,560),0,z),(W,W),borderMode=cv2.BORDER_REFLECT)
        return snow(f,t)
    i=max(j for j in range(len(R)) if CT[j]<=t+1e-4); r=R[i]; u=t-CT[i]; im,fr=CL[i]; e=math.exp(-u/.09); A0=.016*math.exp(-u/.10)
    bg=crop(im[min(len(im)-1,int(u*fr+.01))],r[2],r[3],r[4]*(1+.10*e+.05*u),W,A0*math.sin(t*70),A0*math.cos(t*80)); h=cv2.cvtColor(bg,40); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.12); bg=cv2.cvtColor(h,54)
    k=tb(i,t); p=cv2.LUT(g(k),LUT); h=cv2.cvtColor(p,40); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.10); p=cv2.cvtColor(h,54); p=cv2.addWeighted(p,1.35,cv2.GaussianBlur(p,(0,0),1.8),-.35,0)
    m=bg.reshape(-1,3).mean(0); m=.80+.20*m/max(1,m.max()); p=cv2.convertScaleAbs(cv2.multiply(p,np.array([*m,0],np.float64)))
    a=cv2.resize(A[k],(1080,1920),interpolation=cv2.INTER_CUBIC); a=cv2.LUT(a,CA)
    s=r[7]*(1+.16*e)*(1-.0) ; s*=1-.35*math.exp(-u/.035); hy,hx=HY[i]; fl=-1 if r[9] else 1; M=np.float32([[s*fl,0,r[6]*W-hx*s*fl+A0*600*math.sin(t*60)],[0,s,r[8]*W-hy*s]])
    p=cv2.warpAffine(p,M,(W,W),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_LINEAR); a=cv2.warpAffine(a,M,(W,W),flags=cv2.INTER_LINEAR); a=cv2.GaussianBlur(a,(0,0),.9)
    o=cv2.GaussianBlur(cv2.resize(cv2.dilate(cv2.resize(a,(540,540)),cv2.getStructuringElement(2,(9,9))),(W,W)),(0,0),1.2); sh=cv2.GaussianBlur(cv2.warpAffine(o,np.float32([[1,0,14],[0,1,16]]),(W,W)),(0,0),7)
    for col,al,g_ in((0,sh,.45),(255,o,1.)): mm=cv2.merge([cv2.convertScaleAbs(al,alpha=g_)]*3); bg=cv2.add(cv2.multiply(bg,255-mm,scale=1/255.),cv2.convertScaleAbs(mm,alpha=col/255.))
    mm=cv2.merge([a]*3); bg=cv2.add(cv2.multiply(bg,255-mm,scale=1/255.),cv2.multiply(p,mm,scale=1/255.))
    bg=snow(bg,t)
    if i==len(R)-1: q=min(1,u/.3); q=1+2.7*(q-1)**3+1.7*(q-1)**2; T=cv2.warpAffine(TN,cv2.getRotationMatrix2D((540,TN.shape[0]/2),2*math.sin(t*4),max(.02,q*.98)),(1080,TN.shape[0])); y=1080-TN.shape[0]-40; aa=T[...,3:]/255.; bg[y:y+T.shape[0]]=np.clip(bg[y:y+T.shape[0]]*(1-aa)+T[...,:3],0,255).astype(np.uint8)
    f=(.85 if i==0 else .55 if i%5==0 else .30)*math.exp(-u/(.12 if i%5==0 else .05)); return cv2.addWeighted(bg,1-f,np.full_like(bg,255),f,0) if f>.012 else bg
C=M=None
def frame(t):
    global C,M
    f=base(t)
    if t>CARD0:
        if C is None: C=endcard.card(base(CARD0)); M=endcard.mask()
        f=endcard.put(f,C,M,t,CARD0,DUR,fade=.7,text=.15,tdur=.35,off=.3)
    return f
if __name__=='__main__':
    if sys.argv[1]=='-': sheet(frame,[.3,1.5,2.75]+[x for i in range(len(R)) for x in ([CT[i]+.2] if i%5 else [CT[i]+.2,CT[i]+.95])]+[17.9],'ny.jpg',290,290,8)
    else:
        w=writer(sys.argv[1],W,W,'ny.wav',DUR)
        for n in range(int(DUR*F)): w.stdin.write(frame(n/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait()
