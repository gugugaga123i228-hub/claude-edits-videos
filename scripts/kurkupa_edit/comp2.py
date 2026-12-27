import cv2,numpy as np,subprocess,sys,math,soundfile as sf
sys.path.insert(0,'/home/claude/claude-edits-videos/scripts'); import endcard
W,H=1080,1920; Y0=420; F=60; P=.45455; SD=7.448      # drop position inside the user's sound
TD=7.10; DUR=TD+23.64-SD; g=lambda n:TD+P*n; CARD0=DUR-1.15; FL=1.2
# after the drop: src,start,beats,centre x,y of the square,zoom
SH=[('a1',8.25,2,.55,.30,1.0),('a6',7.9,2,.50,.512,1.2),('a5',21.1,2,.72,.32,1.35),('a2',4.75,2,.50,.62,1.0),('a5',44.0,2,.50,.40,1.10),('a1',23.3,2,.50,.44,1.08),
('a8',49.6,2,.50,.30,1.02),('a9',35.7,2,.50,.40,1.05),('a5',52.12,2,.50,.512,1.15),('a1',37.98,2,.55,.33,1.10),('a9',17.49,2,.50,.42,1.05),('a5',8.6,2,.50,.42,1.05),
('a9',38.5,2,.50,.42,1.05),('a3',14.75,2,.52,.42,1.15),('a8',87.0,2,.50,.36,1.05),('a1',14.0,2,.50,.62,1.05),('a1',12.02,3.62,.50,.36,1.0)]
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
IN,IF,_=rd('a9',0,TD+.05)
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
    n,sr=sf.read('n.wav',always_2d=True); subprocess.run('ffmpeg -v error -y -i s/a9.mp4 -ar 44100 -ac 2 v.wav',shell=True); v,_=sf.read('v.wav',always_2d=True); N=int(DUR*sr); m=np.zeros((N,2)); k=int(TD*sr)
    v=v[:k].copy(); r=int(.012*sr); v[-r:]*=np.linspace(1,0,r)[:,None]; gn=.93/np.abs(n).max(); act=v[np.abs(v).max(1)>.02]; gv=min(.93/np.abs(v).max(),.8*(n[int(8*sr):int(20*sr)]*gn).std()/act.std()); m[:k]=v*gv
    x=n[int(SD*sr)-int(.006*sr):]*gn; x=x.copy(); a=int(.006*sr); x[:a]*=np.linspace(0,1,a)[:,None]; e=min(len(x),N-k+a); m[k-a:k-a+e]+=x[:e]; sf.write('mix2.wav',m,sr); print('voice gain %.2f voice rms %.3f music rms %.3f peak %.2f'%(gv,(act*gv).std(),(x).std(),np.abs(m).max()))
if __name__=='__main__':
    if sys.argv[1]=='-':
        ts=[.1,1.5,2.6,4.0,5.8,6.5,6.95,7.08]+[x for a,L in T for x in(a+.03,a+L-.05)]+[DUR-.45]; ims=[]
        for x in ts: f=cv2.resize(frame(x),(170,302),interpolation=cv2.INTER_AREA); cv2.putText(f,'%.2f'%x,(3,14),0,.45,(0,0,255),2); ims.append(f)
        while len(ims)%14: ims.append(ims[0]*0)
        cv2.imwrite('st.jpg',np.vstack([np.hstack(ims[i:i+14]) for i in range(0,len(ims),14)]))
    else:
        mix(); w=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -i mix2.wav -t {DUR} -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart {sys.argv[1]}",shell=True,stdin=subprocess.PIPE)
        for i in range(int(DUR*F)): w.stdin.write(frame(i/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait()
