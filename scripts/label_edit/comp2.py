import cv2,numpy as np,math,os,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
W=1080;FPS=30;DUR=15.5;D=sys.argv[1] if len(sys.argv)>1 else 'fr'
import json
from plan import SH as SHP,B
SH=[x[:4] for x in SHP][:-1];SH[-1]=(SH[-1][0],SH[-1][1],DUR,SH[-1][3]);GR={x[0]:x[8] for x in SHP if len(x)>8};TRK=json.load(open('trk.json'))
F='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
if not os.path.exists(F): F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def font(sz,w=800):
    f=ImageFont.truetype(F,sz)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def txt(im,xy,s,sz,col,w=800,a='mm'): p=Image.fromarray(im[:,:,::-1]);ImageDraw.Draw(p).text(xy,s,font=font(sz,w),fill=col,anchor=a);return np.array(p)[:,:,::-1].copy()
def vs():
    im=np.zeros((W,W,3),np.uint8);im=txt(im,(540,405),'GPT-6.3 Astra',104,(120,235,215),900);im=txt(im,(540,545),'VS',120,(255,255,255),900);return txt(im,(540,690),'Opus 5.6',124,(255,140,55),900)
VS=vs()
def mklab(s,col,sz=62):
    f=font(sz,800);d=ImageDraw.Draw(Image.new('L',(4,4)));b=d.textbbox((0,0),s,font=f);w,h=b[2]-b[0]+56,sz+38
    im=Image.new('RGBA',(w*2,h*2),(0,0,0,0));dr=ImageDraw.Draw(im);dr.rounded_rectangle((0,0,w*2-1,h*2-1),44,fill=(8,8,12,185),outline=col+(255,),width=6);dr.text((w,h),s,font=font(sz*2,800),fill=col+(255,),anchor='mm')
    a=np.array(im.resize((w,h),Image.LANCZOS)).astype(np.float32);return a[:,:,[2,1,0]],a[:,:,3:]/255.
LA=mklab('GPT-6.3 Astra',(130,240,220));LO=mklab('Opus 5.6',(255,150,65))
def label(im,name,k):
    if name not in TRK:return im
    L,A=(LA if name in('a1','a2','a3','a4') else LO);c=TRK[name];x,y=c[max(0,min(k,len(c)-1))];h,w=A.shape[:2]
    x,y=(x+330,y+h+30) if name=='a2' else (x+300,y+h+90) if name=='d07' else (x,y)
    x=int(min(max(x-w/2,60),W-60-w));y=int(min(max(y-h-14,78),W-h-80));r=im[y:y+h,x:x+w];r[:]=(r*(1-A)+L*A).astype(np.uint8);return im
CNT={}
def load(n,k):
    c=CNT.setdefault(n,len([f for f in os.listdir(D) if f.startswith(n+'_')]));k=max(0,min(k,c-1));im=cv2.imread(f'{D}/{n}_{k:03d}.jpg');return im if im.shape[0]==W else cv2.resize(im,(W,W),interpolation=cv2.INTER_CUBIC)
g=np.arange(256)/255.;S=lambda x:x+.55*x*(1-x)*(2*x-1)*1.25
LUT=np.clip(S(np.clip((g-.035)/.95,0,1))*255,0,255).astype(np.uint8)
yy,xx=np.mgrid[0:W,0:W].astype(np.float32)/W-.5;VG=np.repeat((np.clip(1.06-.62*(xx**2+yy**2),0,1)*255).astype(np.uint8)[...,None],3,2)
HL=np.arange(256,dtype=np.uint8);HL[17:35]=np.round(np.interp(np.arange(17,35),[17,34],[14,23]))
BL={'s02':.12,'d02':.12,'d17':.12,'s01':.4,'d07':.4,'d08':.5,'d11':.45,'d12':.6,'d03':.7,'d06':.5,'d16':.5}
LS=np.clip(255*(.93*g**1.08+.0),0,255).astype(np.uint8)
def grade(im,bl=1.,soft=False):
    im=cv2.LUT(im,LS if soft else LUT);h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);h[...,1]=cv2.multiply(h[...,1],1.10);im=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    s=cv2.resize(im,(270,270),interpolation=cv2.INTER_AREA);m=s.max(2,keepdims=True);sat=(m.astype(int)-s.min(2,keepdims=True))
    k=((m>225)&(sat>90)).astype(np.uint8);b=s*k;wm=(b[...,2]>b[...,0]);b[...,1]=np.where(wm,b[...,1]*.62,b[...,1]).astype(np.uint8);b=cv2.addWeighted(cv2.GaussianBlur(b,(0,0),4),.75,cv2.GaussianBlur(b,(0,0),16),.9,0);b=cv2.resize(b,(W,W),interpolation=cv2.INTER_LINEAR)
    im=cv2.add(im,cv2.convertScaleAbs(b,alpha=bl));im=cv2.multiply(im,VG,scale=1/255.)
    return cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.4),-.35,0)
def gray(im,n):
    if not GR.get(n):return im
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);lo,hi=np.percentile(g[::6,::6],(2,97));hi=max(hi,lo+70);g=np.clip((g.astype(np.float32)-lo)*(232/(hi-lo))+8,0,255);g=(255*(g/255)**.86).astype(np.uint8);return cv2.cvtColor(g,cv2.COLOR_GRAY2BGR)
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
HIT=[(1.09,.022),(5.97,.040),(6.72,.028),(7.08,.028),(7.45,.028),(8.91,.028),(10.40,.028),(10.77,.024),(11.50,.028)]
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
        im=np.zeros((W,W,3),np.uint8);q=1-math.exp(-7*tau);c=min(1,tau/.10)*min(1,max(0,(DUR-t)/.25));im=txt(im,(540,505),'Кто сильнее?',int(112+14*(1-q)),tuple(int(v*c) for v in(255,255,255)),900)
        c2=c*min(1,max(0,(tau-.12)/.15));im=txt(im,(540,600),'GPT-6.3 Astra или Opus 5.6',46,tuple(int(v*c2) for v in(225,225,230)),600);return txt(im,(540,985),'@claude.edits2',32,tuple(int(v*c2*.7) for v in(225,225,230)),600)
    im=label(gray(grade(load(name,int(tau*30+.2)),0 if name in('a1','a2','a4') else .35,name[0]=='a' and name!='a5'),name),name,int(tau*30+.2));ex=SH[i+1][3] if i+1<len(SH) else 'none';nx=SH[i+1][0] if i+1<len(SH) else ''
    last=nx in('TXT','END','a5');P=[]
    NS=28
    for j in range(NS):
        tt=max(a,t-.5/FPS*j/(NS-1.));P.append(np.array(M(tf(kind,tt-a,b-tt,last,ex),shake(tt))))
    if name=='a2':
        for m in P: m[1,2]+=42
    mv=max(np.abs((P[0]-P[-1])@np.array(c)).max() for c in((0,0,1),(W,0,1),(0,W,1),(W,W,1)))
    if mv<1.5: out=cv2.warpAffine(im,P[0],(W,W),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    else:
        ac=np.zeros((W,W,3),np.uint16)
        P=P[::(1 if mv>90 else 3)]
        for m in P: cv2.add(ac,cv2.warpAffine(im,m,(W,W),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101),ac,dtype=cv2.CV_16U)
        out=cv2.convertScaleAbs(ac,alpha=1./len(P))
    if name[0]=='d' and tau<.1 and not GR.get(name):   # rgb split on every hit
        d=int(10*(1-tau/.1))
        if d>0: out[:,d:,2]=out[:,:-d,2].copy();out[:,:-d,0]=out[:,d:,0].copy()
    if i==0: k=min(1,(t-.1)/.45); out=cv2.convertScaleAbs(out,alpha=k) if k<1 else out
    if t>13.0:
        k=min(1,(t-13.0)/.95);k=k*k*(3-2*k);out=cv2.convertScaleAbs(cv2.GaussianBlur(out,(0,0),.1+14*k),alpha=1-k)
        c=min(1,max(0,(t-13.55)/.5))*min(1,max(0,(DUR-.05-t)/.55));v=lambda q:tuple(int(z*c) for z in q)
        if c>0:
            o=txt(np.zeros_like(out),(540,505),'Кто сильнее?',112,v((255,255,255)),900);o=txt(o,(540,600),'GPT-6.3 Astra или Opus 5.6',46,v((225,225,230)),600);o=txt(o,(540,985),'@claude.edits2',32,v((160,160,165)),600);out=cv2.add(out,o)
    for h,A,l in((1.09,.6,.16),(6.72,.6,.14),(8.91,.45,.12),(10.40,.45,.12)):
        if 0<=t-h<l: k=A*(1-(t-h)/l)**1.6; out=cv2.addWeighted(out,1-k,np.full_like(out,255),k,0)
    if 5.965<=t<6.34:
        k=(1-(t-5.97)/.37)**1.5; k=min(1,max(0,k)); out=cv2.addWeighted(out,1-k,np.full_like(out,255),k,0)
        pass
    return out
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{W}','-r',str(FPS),'-i','-','-ss','0','-i','song2.wav','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-t',str(DUR),sys.argv[2]],stdin=subprocess.PIPE)
    for n in range(int(DUR*FPS)): p.stdin.write(frame(n).tobytes())
    p.stdin.close();p.wait()
