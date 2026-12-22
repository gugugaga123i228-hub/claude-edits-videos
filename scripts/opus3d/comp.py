import cv2,numpy as np,math,os,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
W=1080;FPS=30;DUR=14.3;D=sys.argv[1] if len(sys.argv)>1 else 'fr'
B=[5.97,6.34,6.72,7.08,7.45,7.82,8.18,8.55,8.91,9.28,9.65,10.02,10.40,10.77,11.13,11.50,11.86,12.22,12.59,12.96]
SH=[('s01',0.10,2.90,'none'),('s02',2.90,4.18,'left'),('s03',4.18,5.14,'down'),('TXT',5.14,5.50,'none'),('s05',5.50,5.97,'none')]
IN=['zoom','up','left','spin','down','right','up','flip','zoom','down','left','spin','zoom','up','right','flip','down','left','zoom']
SH+=[('d%02d'%(i+1),B[i],B[i+1],IN[i]) for i in range(19)]+[('END',12.96,DUR,'none')]
F='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
if not os.path.exists(F): F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def font(sz,w=800):
    f=ImageFont.truetype(F,sz)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def txt(im,xy,s,sz,col,w=800,a='mm'): p=Image.fromarray(im[:,:,::-1]);ImageDraw.Draw(p).text(xy,s,font=font(sz,w),fill=col,anchor=a);return np.array(p)[:,:,::-1].copy()
def crop(k):
    h=cv2.imread('head_%s.png'%k);yy,xx=np.where(h.max(2)>18);cx,cy=(xx.min()+xx.max())//2,(yy.min()+yy.max())//2;r=max(np.ptp(xx),np.ptp(yy))//2+8;h=cv2.copyMakeBorder(h,300,300,300,300,cv2.BORDER_CONSTANT);return h[cy+300-r:cy+300+r,cx+300-r:cx+300+r]
HN,HO=crop('new'),crop('old')
def paste(im,h,cx,cy,s):
    h=cv2.resize(h,(s,s),interpolation=cv2.INTER_AREA);x,y=cx-s//2,cy-s//2;X0,Y0=max(0,x),max(0,y);X1,Y1=min(W,x+s),min(W,y+s);r=im[Y0:Y1,X0:X1];r[:]=np.maximum(r,h[Y0-y:Y1-y,X0-x:X1-x])
VS=np.zeros((W,W,3),np.uint8);VS=paste_vs=VS
def vs():
    im=np.zeros((W,W,3),np.uint8);paste(im,HN,270,560,360);paste(im,HO,815,585,290)
    im=txt(im,(540,545),'>',170,(255,255,255),900);im=txt(im,(270,310),'5.6',92,(255,150,60),900);return txt(im,(815,385),'5.5',76,(150,190,225),800)
VS=vs()
CNT={}
def load(n,k):
    c=CNT.setdefault(n,len([f for f in os.listdir(D) if f.startswith(n+'_')]));k=max(0,min(k,c-1));im=cv2.imread(f'{D}/{n}_{k:03d}.jpg');return im if im.shape[0]==W else cv2.resize(im,(W,W),interpolation=cv2.INTER_CUBIC)
g=np.arange(256)/255.;S=lambda x:x+.55*x*(1-x)*(2*x-1)*1.25
LUT=np.clip(S(np.clip((g-.035)/.95,0,1))*255,0,255).astype(np.uint8)
yy,xx=np.mgrid[0:W,0:W].astype(np.float32)/W-.5;VG=np.repeat((np.clip(1.06-.62*(xx**2+yy**2),0,1)*255).astype(np.uint8)[...,None],3,2)
HL=np.arange(256,dtype=np.uint8);HL[17:35]=np.round(np.interp(np.arange(17,35),[17,34],[14,23]))
BL={'s02':.12,'d02':.12,'d17':.12,'s01':.4,'d07':.4,'d08':.5,'d11':.45,'d12':.6,'d03':.7,'d06':.5,'d16':.5}
def grade(im,bl=1.):
    im=cv2.LUT(im,LUT);h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);h[...,0]=cv2.LUT(h[...,0],HL);h[...,1]=cv2.multiply(h[...,1],1.12);im=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    s=cv2.resize(im,(270,270),interpolation=cv2.INTER_AREA);m=s.max(2,keepdims=True);sat=(m.astype(int)-s.min(2,keepdims=True))
    k=((m>215)&(sat>70)).astype(np.uint8);b=s*k;wm=(b[...,2]>b[...,0]);b[...,1]=np.where(wm,b[...,1]*.62,b[...,1]).astype(np.uint8);b=cv2.addWeighted(cv2.GaussianBlur(b,(0,0),4),.75,cv2.GaussianBlur(b,(0,0),16),.9,0);b=cv2.resize(b,(W,W),interpolation=cv2.INTER_LINEAR)
    im=cv2.add(im,cv2.convertScaleAbs(b,alpha=bl));im=cv2.multiply(im,VG,scale=1/255.)
    return cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.4),-.35,0)
def tf(kind,tau,left,last,ex):
    """-> scale,rot(deg),dx,dy (fraction)"""
    s,r,x,y=1.07,0.,0.,0.
    e=math.exp(-15*tau);o=e*math.cos(24*tau)
    if kind=='zoom': s*=1+.55*o
    if kind in('up','down'): y+=(1 if kind=='up' else -1)*.42*o; s*=1+.06*e
    if kind in('left','right'): x+=(1 if kind=='left' else -1)*.42*o; s*=1+.06*e
    if kind=='spin': r+=48*o; s*=1+.30*e
    if kind=='flip': r+=100*math.exp(-20*tau)*math.cos(12*tau); s*=1+.35*e
    if left<.075 and not last:   # accelerate out in the direction of the next clip
        k=(1-left/.075)**2
        if ex=='zoom': s*=1+.35*k
        if ex=='up': y-=.30*k
        if ex=='down': y+=.30*k
        if ex=='left': x-=.30*k
        if ex=='right': x+=.30*k
        if ex=='spin': r-=26*k; s*=1+.15*k
        if ex=='flip': r-=60*k; s*=1+.2*k
    return s,r,x,y
HIT=[(1.09,.030),(5.97,.040),(8.70,.022),(10.05,.030),(12.24,.030)]
def shake(t):
    x=y=r=0
    for h,a in HIT:
        d=t-h
        if 0<=d<.45: k=a*math.exp(-9*d); x+=k*math.sin(d*95); y+=k*math.cos(d*78); r+=k*60*math.sin(d*70)
    return x,y,r
def M(p,sh):
    s,r,x,y=p;m=cv2.getRotationMatrix2D((W/2,W/2),r+sh[2],s);m[0,2]+=(x+sh[0])*W;m[1,2]+=(y+sh[1])*W;return m
def frame(n):
    t=n/FPS
    if t<.10: return np.zeros((W,W,3),np.uint8)
    i=next(k for k,s in enumerate(SH) if s[1]-1e-6<=t+.0005<s[2]) if t<DUR-1e-3 else len(SH)-1
    name,a,b,kind=SH[i];tau=t-a
    if name=='TXT':
        k=(.42,.42,.42,.66,.66,.72,1.02,1.05,1.08,1.35,1.6)[min(10,int(tau*30+.01))];m=cv2.getRotationMatrix2D((W/2,W/2),0,k);return cv2.warpAffine(VS,m,(W,W),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR)
    if name=='END':
        im=np.zeros((W,W,3),np.uint8);q=1-math.exp(-7*tau);c=min(1,tau/.10)*min(1,max(0,(DUR-t)/.25));im=txt(im,(540,505),'Claude Opus 5.6',int(98+14*(1-q)),tuple(int(v*c) for v in(255,142,60)),900)
        c2=c*min(1,max(0,(tau-.12)/.15));im=txt(im,(540,600),'этот эдит он сделал кодом',40,tuple(int(v*c2) for v in(225,225,230)),600);return txt(im,(540,985),'@claude.edits2',32,tuple(int(v*c2*.7) for v in(225,225,230)),600)
    im=grade(load(name,int(tau*30+.2)),BL.get(name,.8));ex=SH[i+1][3] if i+1<len(SH) else 'none';nx=SH[i+1][0] if i+1<len(SH) else ''
    last=nx in('TXT','END','s05');P=[]
    NS=28
    for j in range(NS):
        tt=max(a,t-.5/FPS*j/(NS-1.));P.append(np.array(M(tf(kind,tt-a,b-tt,last,ex),shake(tt))))
    mv=max(np.abs((P[0]-P[-1])@np.array(c)).max() for c in((0,0,1),(W,0,1),(0,W,1),(W,W,1)))
    if mv<1.5: out=cv2.warpAffine(im,P[0],(W,W),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    else:
        ac=np.zeros((W,W,3),np.uint16)
        P=P[::(1 if mv>90 else 3)]
        for m in P: cv2.add(ac,cv2.warpAffine(im,m,(W,W),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101),ac,dtype=cv2.CV_16U)
        out=cv2.convertScaleAbs(ac,alpha=1./len(P))
    if name[0]=='d' and tau<.1:   # rgb split on every hit
        d=int(10*(1-tau/.1))
        if d>0: out[:,d:,2]=out[:,:-d,2].copy();out[:,:-d,0]=out[:,d:,0].copy()
    if i==0: k=min(1,(t-.1)/.45); out=cv2.convertScaleAbs(out,alpha=k) if k<1 else out
    for h,A,l in((1.09,.55,.16),(8.70,.35,.12),(12.22,.5,.2)):
        if 0<=t-h<l: k=A*(1-(t-h)/l)**1.6; out=cv2.addWeighted(out,1-k,np.full_like(out,255),k,0)
    if 5.965<=t<6.34:
        k=(1-(t-5.97)/.37)**1.5; k=min(1,max(0,k)); out=cv2.addWeighted(out,1-k,np.full_like(out,255),k,0)
        z=np.full_like(out,255);z=txt(z,(540,560),'+0.1',330,(0,0,0),900);mk=(255-z);out=cv2.subtract(out,cv2.convertScaleAbs(mk,alpha=min(1,k*1.5)))
    return out
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{W}','-r',str(FPS),'-i','-','-ss','0','-i','song.wav','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-t',str(DUR),sys.argv[2]],stdin=subprocess.PIPE)
    for n in range(int(DUR*FPS)): p.stdin.write(frame(n).tobytes())
    p.stdin.close();p.wait()
