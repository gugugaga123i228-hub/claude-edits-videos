import cv2,numpy as np,math,os,sys,subprocess,glob
from PIL import Image,ImageDraw,ImageFont
from plan import S
W=1080;FPS=30;DUR=14.0
F='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def font(z,w):
    f=ImageFont.truetype(F,z);f.set_variation_by_axes([w]);return f
def txt(im,xy,s,z,col,w=800): p=Image.fromarray(im[:,:,::-1]);ImageDraw.Draw(p).text(xy,s,font=font(z,w),fill=col,anchor='mm');return np.array(p)[:,:,::-1].copy()
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'; FM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
H=W;_k=np.linspace(0,1,H)[:,None,None];CARD=np.zeros((H,W,3),np.uint8);CARD[:]=(np.array([18,8,24])*(1-_k)+np.array([90,30,120])*_k).astype(np.uint8)
_m=Image.new('L',(W,H));_d=ImageDraw.Draw(_m)
for _s,_y,_f in(('ИИ-ЭДИТЫ',H//2-120,ImageFont.truetype(FB,150)),('@claude.edits2',H//2+70,ImageFont.truetype(FM,70))):_d.text(((W-_d.textlength(_s,font=_f))/2,_y),_s,font=_f,fill=255)
MASK=np.repeat(np.array(_m)[...,None],3,2);WHITE=np.full((H,W,3),255,np.uint8)
CNT={x[0]:len(glob.glob(f'fr/{x[0]}_*.jpg')) for x in S};C={}
g=np.arange(256)/255.
con=lambda x,k:x+k*x*(1-x)*(2*x-1)
def lut(gm,k,lo,hi): return np.clip(255*(lo+(hi-lo)*con(np.clip(g,0,1)**gm,k)),0,255).astype(np.uint8)
LB,LG,LR=lut(.86,.55,.012,1.),lut(.90,.60,.0,.985),lut(.93,.65,.0,.975)
yy,xx=np.mgrid[0:W,0:W].astype(np.float32)/W-.5;VG=np.repeat((np.clip(1.05-.55*(xx**2+yy**2),0,1)*255).astype(np.uint8)[...,None],3,2)
LIFT={'a3':.70,'a4':.66,'a5':.80,'d09':.66,'d05':.85,'d08':.85,'a1':.85}
def clip(n,t):
    """graded frame of clip n at timeline time t (clips carry .13 s handles)"""
    x=next(q for q in S if q[0]==n);i=max(0,min(CNT[n]-1,int((t-x[1]+.13)*30+.3)))
    if (n,i) in C:return C[n,i]
    im=cv2.imread(f'fr/{n}_{i:03d}.jpg')
    if n in LIFT: im=cv2.LUT(im,(255*g**LIFT[n]).astype(np.uint8))
    im=cv2.merge([cv2.LUT(c,l) for c,l in zip(cv2.split(im),(LB,LG,LR))])
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);h[...,1]=cv2.multiply(h[...,1],1.10);im=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    s=cv2.resize(im,(270,270),interpolation=cv2.INTER_AREA);m=((s[...,0]>185)&(s[...,0].astype(int)-s[...,2]>60)|(s.min(2)>236)).astype(np.uint8)[...,None]
    b=s*m;b=cv2.addWeighted(cv2.GaussianBlur(b,(0,0),4),.45,cv2.GaussianBlur(b,(0,0),15),.55,0);im=cv2.add(im,cv2.convertScaleAbs(cv2.resize(b,(W,W)),alpha=min(1.,(.045/max(.045,float(m.mean())))**1.3)))
    im=cv2.addWeighted(im,1.4,cv2.GaussianBlur(im,(0,0),1.5),-.4,0)
    if len(C)>8:C.clear()
    C[n,i]=im;return im
def warp(im,s,r,x,y):
    m=cv2.getRotationMatrix2D((W/2,W/2),r,s);m[0,2]+=x*W;m[1,2]+=y*W;return cv2.warpAffine(im,m,(W,W),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
HIT={5.15:.030,8.73:.022,9.25:.022,10.79:.016}
def base(t):
    a=max(q[1] for q in S if q[1]<=t+1e-6);d=t-a;s=1.045+(.075*math.exp(-9*d) if a>.1 else 0);x=y=r=0
    for h,A in HIT.items():
        e=t-h
        if 0<=e<.45:k=A*math.exp(-9*e);x+=k*math.sin(e*92);y+=k*math.cos(e*75);r+=k*45*math.sin(e*66)
    return s,r,x,y
def ease(p): p=min(1,max(0,p));return 4*p**3 if p<.5 else 1-(2-2*p)**3/2
R=.10   # half width of a transition, the beat sits in its middle
def inst(t,A,B,kind,c):
    """image at exact instant t; A,B = clip pictures around cut c (B may be None)"""
    s,r,x,y=base(t)
    if kind is None:return warp(A,s,r,x,y)
    p=ease((t-c+R)/(2*R))
    if kind in('up','down','left','right','strip'):
        dx,dy={'up':(0,-1),'down':(0,1),'strip':(0,1),'left':(-1,0),'right':(1,0)}[kind]
        a=warp(A,1.045,0,0,0);b=warp(B,1.045,0,0,0);o=np.empty_like(a);k=int(round(p*W))
        if dy==1:o[k:]=a[:W-k];o[:k]=b[W-k:]
        elif dy==-1:o[:W-k]=a[k:];o[W-k:]=b[:k]
        elif dx==1:o[:,k:]=a[:,:W-k];o[:,:k]=b[:,W-k:]
        else:o[:,:W-k]=a[:,k:];o[:,W-k:]=b[:,:k]
        return o
    if kind=='zoom': return warp(A,1.045+2.2*p,0,0,0) if p<.5 else warp(B,1.045+1.5*(1-p),0,0,0)
    if kind=='spin': return warp(A,1.045+1.2*p,-75*p,0,0) if p<.5 else warp(B,1.045+1.2*(1-p),75*(1-p),0,0)
def frame(n):
    t=n/FPS;i=max(k for k,q in enumerate(S) if q[1]<=t+1e-6);cur=S[i];nx=S[i+1] if i+1<len(S) else None
    kind=None;c=None;A=B=None
    if i and cur[3]!='box' and t<cur[1]+R:kind,c,pa,pb=cur[3],cur[1],S[i-1][0],cur[0]
    elif nx and nx[3]!='box' and t>nx[1]-R-1/FPS:kind,c,pa,pb=nx[3],nx[1],cur[0],nx[0]
    if kind:A,B=clip(pa,t).copy(),clip(pb,t).copy()
    else:A=clip(cur[0],t)
    N=(44 if kind in('up','down','left','right','strip') else 20) if kind else (8 if any(0<=t-h<.35 for h in HIT) or t-cur[1]<.12 else 1);ac=np.zeros((W,W,3),np.uint16)
    for j in range(N):
        tt=max(0,t-(.62/FPS)*j/max(1,N-1)+(.3/FPS if kind else 0));cv2.add(ac,inst(tt,A,B,kind,c),ac,dtype=cv2.CV_16U)
    out=cv2.convertScaleAbs(ac,alpha=1./N)
    # window that grows into the drop (4.89 -> 5.15), as in the reference
    if 4.89<=t<5.15:
        q=(t-4.89)/.26;z=.42+.06*q if q<.55 else .453+.58*((q-.55)/.45)**2.2;z=min(1,z);w=int(W*z);b=cv2.resize(warp(clip('d01',5.03+.12*q),1.045,0,0,0),(w,w),interpolation=cv2.INTER_AREA)
        if q>.6:k=int(3+22*(q-.6))|1;b=cv2.GaussianBlur(b,(k,k),0)
        out=cv2.convertScaleAbs(out,alpha=.62-.2*q);o=(W-w)//2;out[o:o+w,o:o+w]=b
    for h,A_,l in((5.15,.8,.19),(6.17,.28,.12),(7.20,.30,.12),(8.23,.28,.12),(9.25,.5,.14),(10.27,.3,.12),(10.79,.45,.2)):
        if -.02<=t-h<l:k=A_*(1-max(0,t-h)/l)**1.6;out=cv2.addWeighted(out,1-k,np.full_like(out,255),k,0)
    if 0<=t-5.15<.13:
        d=int(12*(1-(t-5.15)/.13))
        if d>0:out[:,d:,2]=out[:,:-d,2].copy();out[:,:-d,0]=out[:,d:,0].copy()
    out=cv2.multiply(out,VG,scale=1/255.)
    if t<.12:out=cv2.convertScaleAbs(out,alpha=.35+.65*t/.12)
    if t>11.6:
        u=min(1,(t-11.6)/1.25);e=u*u*(3-2*u);out=cv2.addWeighted(cv2.GaussianBlur(out,(0,0),.1+13*e),1-e,CARD,e,0)
        ta=min(1,max(0,(t-12.05)/.7));ta=ta*ta*(3-2*ta)
        if ta>0:out=np.where(MASK>0,cv2.addWeighted(out,1-ta,WHITE,ta,0)*(MASK/255.)+out*(1-MASK/255.),out).astype(np.uint8)
        f=min(1,max(0,(DUR-.05-t)/.5));out=cv2.convertScaleAbs(out,alpha=f)
    return out
if __name__=='__main__':
    if sys.argv[1]=='t':
        I=[]
        for n in eval(sys.argv[2]):q=cv2.resize(frame(n),(270,270),interpolation=cv2.INTER_AREA);cv2.putText(q,'%d %.2f'%(n,n/30),(4,14),0,.45,(0,255,0),1);I.append(q)
        while len(I)%8:I.append(I[0]*0)
        cv2.imwrite('c.jpg',np.vstack([np.hstack(I[k:k+8]) for k in range(0,len(I),8)]))
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{W}','-r','30','-i','-','-i','song.wav','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-t',str(DUR),sys.argv[1]],stdin=subprocess.PIPE)
        for n in range(int(DUR*FPS)):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
