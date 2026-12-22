"""JudeLow edit: python3 comp.py out.mp4 | python3 comp.py - t1 t2 ... (stills)"""
import sys,subprocess,numpy as np,cv2,math
sys.path.insert(0,'/home/claude/claude-edits-videos/scripts'); import endcard
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(2)
FPS=60; D=11.40; TE=17.30; CARD0=TE; DUR=18.9
# v2: exact reference timings (r4), no speed changes.  src,start,END time,cx,cy,zoom,trans,_,gamma
S=[('mexi',15.75,11.97,.66,.40,1.0,'panel',1,1.35),('bitz2',24.24,12.36,.41,.42,1.1,'cut',1,1.15),('murph',45.0,12.70,.49,.42,1.0,'zoomout',1,1),('bitz',61.95,13.00,.53,.4,1.0,'pop',1,1.15),
('pov',7.12,13.48,.5,.45,1.0,'slide',1,1.1),('ghost',4.4,13.83,.33,.35,1.15,'pop',1,1.1),('ghost',12.6,14.22,.5,.5,1.0,'flash',1,1),('ghost',18.2,14.60,.47,.42,1.0,'pop',1,1.05),('skep',23.45,14.90,.33,.42,1.0,'cut',1,1.05),
('bitz2',59.95,15.36,.33,.45,1.0,'panel',1,1.1),('bitz',67.25,15.76,.5,.45,1.0,'cut',1,1.15),('mexi',19.93,16.13,.68,.55,1.0,'flash',1,1.4),('murph',30.9,16.235,.53,.45,1.0,'cut',1,1.05),('murph',31.0,16.70,.52,.36,1.75,'pop',1,1.05),
('bitz2',58.25,16.87,.55,.45,1.0,'cut',1,1),('pov',.05,17.13,.5,.47,1.0,'zoomout',1,1.05),('bitz2',44.62,17.30,.57,.45,1.0,'pop',1,1)]
FR={'bitz2':24,'bitz':24,'mexi':24,'lucky':24,'pov':30,'ghost':30,'skep':30,'murph':30}
t=11.36; T=[]
for s in S: T.append((t,s[2])); t=s[2]
def load(f,ss,d,fps,w=1920):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{ss:.3f}','-t',f'{d:.3f}','-i',f's/{f}.mp4','-vf',f'fps={fps},scale={w}:1080:flags=lanczos','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,1080,w,3)
C={}
def frames(i):
    if i not in C:
        for k in [k for k in C if k<i-1]: del C[k]
        s=S[i]; a,b=T[i]; C[i]=load(s[0],s[1],b-a+.35,FR[s[0]])
    return C[i]
LUT={}
def lut(g):
    if g not in LUT:
        x=np.linspace(0,1,256)**(1/g); x=x+.10*(x-.5)*(1-(2*x-1)**2)*2*.5; LUT[g]=np.clip(x*255,0,255).astype(np.uint8)
    return LUT[g]
intro=load('intro',0,12,30,1140); print('intro',len(intro),file=sys.stderr)
intro3=load('intro3',0,2,30,1140)
ICUT=[0]+[x-1.217 for x in(2.0,3.8,5.33,7.03,8.67,9.43,10.37,11.07,11.87,12.27)]+[99]
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def einout(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def warp(im,cx,cy,z,dx=0,dy=0,rot=0,size=1080):
    h,w=im.shape[:2]; X=cx*w; Y=cy*h; hw=540/z
    X=min(max(X,hw),w-hw); Y=min(max(Y,hw),h-hw)
    c,s=math.cos(rot)*z,math.sin(rot)*z
    M=np.float32([[c,-s,540-c*X+s*Y+dx],[s,c,540-s*X-c*Y+dy]])
    return cv2.warpAffine(im,M,(1080,1080),flags=cv2.INTER_CUBIC if z>1.02 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def src(i,t):
    a,b=T[i]; t=min(t,b+.3); F=frames(i); s=S[i]; n=b-a; u=(t-a)
    # velocity: fast in, slow in the middle, fast out
    x=min(1,max(0,u/n)); v=u
    im=F[min(len(F)-1,max(0,int(v*s[7]*FR[s[0]]+1e-3)))]
    return im
def xf(i,t):
    """zoom,dx,dy,rot,cx,cy at time t"""
    s=S[i]; a,b=T[i]; u=min(t-a,b-a+.0) if i==len(S)-1 else t-a; n=b-a; z=s[5]*(1+.07*min(1,max(0,u/n))); dx=dy=rot=0
    tr=s[6]
    if tr=='pop': z*=1+.38*(1-ease(u/.2)); 
    if tr=='zoomout': z*=1+.85*(1-ease(u/.26))
    if tr=='flash': z*=1+.25*(1-ease(u/.2))
    if tr in('pop','flash','cut'):
        k=math.exp(-u*16)*(22 if tr!='cut' else 14); dx+=k*math.sin(u*95+i); dy+=k*math.cos(u*83+i*2); rot+=k*.0007*math.sin(u*70)
    if tr=='slide': dy+=1080*(1-ease((u+.06)/.2))
    # exit push-in (reference move) unless the next one slides
    if i+1<len(S) and S[i+1][6] in('cut','zoomout','flash') and s[2]:
        e=max(0,(u-(n-.13))/.13); z*=1+.75*e**2.2; rot+=.05*e**2*(1 if i%2 else -1)
    return z,dx,dy,rot
def shot(i,t):
    s=S[i]; im=src(i,t); q=[xf(i,t+k/FPS*.75) for k in(0,.2,.4,.6,.8,1)]
    mv=abs(q[0][0]-q[-1][0])*540+abs(q[0][1]-q[-1][1])+abs(q[0][2]-q[-1][2])
    if mv<3: return warp(im,s[3],s[4],*q[0])
    acc=np.zeros((1080,1080,3),np.uint16)
    for a in q: acc+=warp(im,s[3],s[4],*a)
    return (acc//6).astype(np.uint8)
VIG=np.ones((1080,1080),np.float32); yy,xx=np.mgrid[-1:1:1080j,-1:1:1080j]; VIG=(1-.20*np.clip((xx**2+yy**2)-.55,0,1.5)/1.45).astype(np.float32); VIG=(cv2.merge([VIG]*3)*255).astype(np.uint8)
def grade(o,g):
    o=cv2.LUT(o,lut(g)); G=cv2.cvtColor(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); o=cv2.addWeighted(o,1.16,G,-.16,0)
    return cv2.multiply(o,VIG,scale=1/255)
def sharpen(o): return cv2.addWeighted(o,1.25,cv2.GaussianBlur(o,(0,0),1.4),-.25,0)
def body(i,t):
    s=S[i]; a,b=T[i]; o=shot(i,t)
    if s[6]=='slide' and t<a+.16:
        pass
    return grade(o,s[8])
W=[(.12,'ТЫ'),(.25,'ГОТОВ?'),(.78,'КАК'),(1.04,'НИКОГДА'),(1.9,''),(2.47,'О'),(2.65,'БОЖЕ'),(2.98,'ДЖУД'),(3.34,'ИХ'),(3.52,'ТАК'),(3.85,'МНОГО'),(4.5,''),(6.0,'ЛАДНО'),(6.53,'ГОТОВЬСЯ'),(7.33,'3'),(8.13,'2'),(9.0,'1'),(9.81,'АЙОГИМА'),(10.4,'')]
FN='/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf'
CAP={}
def cap(w):
    if w not in CAP:
        big=w in'321'; f=ImageFont.truetype(FN,128 if big else 84); f.set_variation_by_axes([75,900] if False else [900,75])
        l,tp,r,bt=f.getbbox(w); m=Image.new('RGB',(r-l+44,bt-tp+40),(0,0,0)); ImageDraw.Draw(m).text((22-l,20-tp),w,font=f,fill=(255,255,255)); CAP[w]=np.array(m)[...,::-1]
    return CAP[w]
def words(o,t):
    k=[x for x in W if x[0]<=t]
    if k and k[-1][1]:
        u=t-k[-1][0]; m=cap(k[-1][1]); z=1+.22*(1-ease(u/.1)); m=cv2.resize(m,None,fx=z,fy=z,interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR); h,w=m.shape[:2]; y=930-h//2; x=540-w//2; o=o.copy(); o[y:y+h,x:x+w]=m
    return o
def introf(t):
    j=max(k for k in range(len(ICUT)) if ICUT[k]<=t+1e-4); im=intro[min(len(intro)-1,int((t+.117)*30+1e-3))]
    if j==5: im=intro3[min(len(intro3)-1,int((t+1.217-8.5)*30+1e-3))]
    u=t-ICUT[j]; z=1+.028*u+ (.05*(1-ease(u/.18)) if j else 0); dx=dy=0
    if t>10.89: k=26*math.exp(-(t-10.89)*4); dx=k*math.sin(t*88); dy=k*math.cos(t*71); z+=.05
    return words(cv2.multiply(cv2.LUT(warp(im,.5,.5,z,dx,dy),lut(1.04)),VIG,scale=1/255),t)
PN={0:(11.36,11.46,11.59),9:(14.87,14.93,14.985)}
def panel(i,t):
    PA,PB,PC=PN[i]; bg=introf(t) if i==0 else body(i-1,min(t,T[i-1][1]-.001) if t<T[i-1][1] else T[i-1][1]-.14)
    fr=grade(warp(src(i,max(t,T[i][0])),S[i][3],S[i][4],1),S[i][8]); acc=np.zeros((1080,1080,3),np.uint16)
    for k in range(6):
        q=t+k/6*.8/FPS
        if q<PB:
            e=ease((q-PA)/(PB-PA)); sc=.32; y=(1200+(330-1200)*e) if i==0 else 330
            if i: sc=.34*max(.3,e)
        else: e=einout((q-PB)/(PC-PB)); sc=.33+.67*e; y=330+210*e
        n=max(2,int(1080*sc)); m=cv2.resize(fr,(n,n),interpolation=cv2.INTER_AREA) if n<1080 else fr; o=bg.copy(); x0=540-n//2; y0=int(y)-n//2
        a,b=max(0,y0),min(1080,y0+n)
        if b>a: o[a:b,x0:x0+n]=m[a-y0:b-y0]
        acc+=o
    return (acc//6).astype(np.uint8)
CARD=MASK=None
def frame(t):
    global CARD,MASK
    if t<PN[0][0]: return introf(t)
    for q in PN:
        if PN[q][0]<=t<PN[q][2]: return panel(q,t)
    i=max(k for k in range(len(S)) if T[k][0]<=t+1e-4); s=S[i]; a,b=T[i]; o=body(i,t)
    if s[6]=='slide' and t<a+.14:   # push up: the old frame leaves through the top
        y=int(xf(i,t)[2])
        if y>4:
            p=grade(shot(i-1,min(t,T[i-1][1]+.13)),S[i-1][8]); o=np.vstack([p[1080-y:] if False else p[-y:],o[y:]]) if y<1080 else p
            o=cv2.blur(o,(1,max(1,min(61,y//5)|1)))
    if s[6]=='flash': 
        f=.75*math.exp(-(t-a)*17); o=cv2.addWeighted(o,1-f*.6,np.full_like(o,255),f*.6,0)
    if t>=TE:
        if CARD is None: CARD=endcard.card(o); MASK=endcard.mask()
        e=min(1,(t-TE+.02)/.14); e=e*e*(3-2*e); o=cv2.addWeighted(cv2.GaussianBlur(o,(0,0),.5+26*e),1-e,CARD,e,0)
        u=t-17.44
        if u>=0:   # the text lands with the hit in the reference sound
            z=1+.16*(1-ease(u/.16)); k=cv2.warpAffine(MASK,np.float32([[z,0,540-540*z],[0,z,540-540*z]]),(1080,1080))/255.*min(1,u/.05+.3); o=(o*(1-k)+255*k).astype(np.uint8)
        o=cv2.convertScaleAbs(o,alpha=min(1,max(0,(DUR-.05-t)/.45)))
    return o
if __name__=='__main__':
    if sys.argv[1]=='-':
        L=[cv2.resize(frame(float(x)),(360,360),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]
        while len(L)%6: L.append(L[0]*0)
        cv2.imwrite('st.jpg',np.vstack([np.hstack(L[k:k+6]) for k in range(0,len(L),6)])); sys.exit()
    w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1080','-r',str(FPS),'-i','-','-i','mix2.wav','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    N=int(DUR*FPS)
    for k in range(N): w.stdin.write(frame(k/FPS).tobytes())
    w.stdin.close(); w.wait()
