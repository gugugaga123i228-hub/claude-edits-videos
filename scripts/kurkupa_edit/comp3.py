import cv2,numpy as np,subprocess,sys,math,soundfile as sf
sys.path.insert(0,'/home/claude/claude-edits-videos/scripts'); import endcard
W,H=1080,1920; Y0=420; F=60; P=.6675; OV=.1060; OS=15.2466   # times are on the reference's own clock: voice clip = t+OV, song = t+OS
TD=16.088+P; DUR=TD+16*P+1.75; g=lambda n:TD+P*n; CARD0=DUR-1.2; FL=1.2
# after the drop: src,start,beats,centre x,y of the square,zoom
SH=[(q[0],q[1],1 if i<16 else 1.75/P)+tuple(q[2:]) for i,q in enumerate([('a1',8.35,.55,.30,1.0),('a6',7.9,.50,.512,1.2),('a5',21.1,.72,.32,1.35),('a2',4.75,.50,.62,1.0),('a5',44.0,.50,.40,1.10),('a1',23.9,.50,.44,1.08),
('a8',49.6,.50,.30,1.02),('a9',35.7,.50,.40,1.05),('a5',52.12,.50,.512,1.15),('a1',37.98,.55,.33,1.10),('a9',17.49,.50,.42,1.05),('a5',8.65,.50,.42,1.05),
('a9',38.55,.50,.42,1.05),('a3',14.85,.52,.42,1.15),('a8',87.2,.50,.36,1.05),('a1',14.0,.50,.62,1.05),('a1',12.02,.50,.36,1.0)])]
enc=lambda f:cv2.imencode('.jpg',f,[1,96])[1]; dec=lambda b:cv2.imdecode(b,1)
def rd(s,t0,L):
    c=cv2.VideoCapture(f's/{s}.mp4'); fr=c.get(5); c.set(1,int(round(t0*fr))); im=[];q=[]
    for _ in range(int(L*fr)+3):
        ok,f=c.read()
        if ok: im.append(enc(f)); q.append(cv2.resize(f,(54,96)).astype(int))
    d=[abs(x-y).mean() for x,y in zip(q,q[1:])]; m=np.median(d); return im,fr,[k+1 for k,v in enumerate(d) if v>max(16,6*m)]
CL=[];T=[];n=0
for i,s in enumerate(SH):
    a=g(n); L=min(DUR,g(n+s[2]))-a; im,fr,ks=rd(s[0],s[1],L)
    if ks: print(i,s[:2],'source cuts',[round(s[1]+k/fr,2) for k in ks],'of',len(im))
    h=[k for k in ks if k<10]; t=[k for k in ks if k>=len(im)*.6]; im=im[h[-1] if h else 0:t[0] if t else None]; CL.append((im,fr)); T.append((a,L)); n+=s[2]
print('beats',n,'end',g(n),'dur',DUR)
IN,IF,_=rd('in',OV,TD+.05)
def look(f):
    f=cv2.addWeighted(f,1.3,cv2.GaussianBlur(f,(0,0),1.2),-.3,0); h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.12); return cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
def sq(i,t):
    im,fr=CL[i]; a,L=T[i]; u=max(0,t-a); f=dec(im[min(int(u*fr*min(1,len(im)/((L+.03)*fr))+.01),len(im)-1)]); s=SH[i]; z=s[5]*(1+.035*min(1.2,u/L)); h,w=f.shape[:2]; sc=w/W/z; hw=sc*W/2
    X=np.clip(s[3]*w,hw,w-hw); Y=np.clip(s[4]*h,hw,h-hw); return look(cv2.warpAffine(f,np.float32([[sc,0,X-hw],[0,sc,Y-hw]]),(W,W),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP))
CARD=MASK=None
def frame(t):
    global CARD,MASK
    if t<TD-1e-4: return look(dec(IN[min(int(t*IF+.01),len(IN)-1)]))
    i=max(j for j in range(len(SH)) if T[j][0]<=t+1e-4); s=sq(i,t)
    if t>CARD0:
        if CARD is None: CARD=endcard.card(sq(len(SH)-1,CARD0)); MASK=endcard.mask()
        s=endcard.put(s,CARD,MASK,t,CARD0,DUR)
    o=np.zeros((H,W,3),np.uint8); o[Y0:Y0+W]=s; fl=1-(t-TD)/FL
    return cv2.addWeighted(o,1-fl,np.full_like(o,255),fl,0) if fl>0 else o
def mix():
    v,sr=sf.read('in.wav',always_2d=True); x,_=sf.read('so.wav',always_2d=True); N=int(DUR*sr); t=np.arange(N)/sr
    V=v[int(OV*sr):][:N]; V=np.pad(V,((0,N-len(V)),(0,0))); X=x[int(OS*sr):][:N]
    ev=np.interp(t,[0,14.0,14.5,TD-.03,TD-.01],[1,1,.45,.45,0]); ex=np.interp(t,[13.95,14.45,TD-.02,TD,DUR-1.35,DUR-.05],[0,.55,.55,1,1,0])
    k=int(14*sr); gv=.90/np.percentile(np.abs(V[:k]),99.95); gx=.93/np.abs(X[int(TD*sr):]).max(); m=np.tanh(1.0*V*gv*ev[:,None])/np.tanh(1.) * .93 +X*gx*ex[:,None]
    pk=np.abs(m).max(); m*=min(1,.95/pk); sf.write('mix2.wav',m,sr); q=V[:k]*gv; q=q[np.abs(q).max(1)>.03]; print('gv %.2f gx %.2f voice rms %.3f music rms %.3f peak %.2f'%(gv,gx,q.std(),(X[int(TD*sr):int((TD+9)*sr)]*gx).std(),pk))
if __name__=='__main__':
    if sys.argv[1]=='-':
        ts=[.05,2,3.6,5,7.5,9,11.5,13.5,15.5,16.7]+[x for a,L in T for x in(a+.03,a+L-.05)]+[DUR-.5]; ims=[]
        for x in ts: f=cv2.resize(frame(x),(170,302),interpolation=cv2.INTER_AREA); cv2.putText(f,'%.2f'%x,(3,14),0,.45,(0,0,255),2); ims.append(f)
        while len(ims)%14: ims.append(ims[0]*0)
        cv2.imwrite('st.jpg',np.vstack([np.hstack(ims[i:i+14]) for i in range(0,len(ims),14)]))
    else:
        mix(); w=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -i mix2.wav -t {DUR} -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart {sys.argv[1]}",shell=True,stdin=subprocess.PIPE)
        for i in range(int(DUR*F)): w.stdin.write(frame(i/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait()
