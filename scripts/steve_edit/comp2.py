"""Steve edit: python3 comp.py out.mp4 | python3 comp.py - t1 t2 ..."""
import sys,subprocess,numpy as np,cv2,math
sys.path.insert(0,'/home/claude/claude-edits-videos/scripts'); import endcard
D=1.567; TE=17.083; DUR=19.75
cv2.setNumThreads(2); FPS=60; CARD0=17.35
# v2: the user's reference sound untouched + its exact cut times, no speed changes.  src,start,cx,cy,zoom,trans,gamma
CUT=[1.567,2.083,2.617,3.15,3.65,4.133,4.617,5.10,5.60,6.10,6.60,7.10,7.617,8.117,8.60,9.10,9.583,10.067,10.55,11.05,11.55,12.083,12.60,13.15,13.65,14.133,14.60,15.10,15.583,16.083,16.583,17.083]
S0=[('nether',9.12,.285,.42,1.32,'flash',1.25),('skies',1.9,.52,.5,1.05,'k',.95),('tales',16.8,.53,.5,1.08,'k',1),('wild',9.75,.46,.58,1.3,'k',1.25),('trials',32.15,.47,.5,1.12,'k',1.15),
('caves2',58.65,.5,.5,1.05,'k',1.2),('tales',57.1,.42,.5,1.05,'k',1.1),('trials',5.15,.52,.5,1.08,'k',1.0),('nether',32.7,.52,.5,1.2,'k',1.2),('caves1',21.35,.27,.55,1.2,'k',1),
('tales',27.65,.38,.5,1.08,'k',1),('trials',41.8,.62,.5,1.05,'k',1.15),('caves2',.9,.48,.45,1.25,'k',1.2),('tales',92.45,.44,.5,1.05,'k',1.15),('trials',88.42,.4,.5,1.05,'k',1.05),
('trials',21.2,.52,.5,1.1,'k',1.15),('nether',21.38,.25,.42,1.25,'flash',1.25),('tales',11.75,.5,.62,1.6,'k',1),('caves2',47.35,.73,.52,1.7,'k',1.3),('tales',22.46,.45,.5,1.1,'k',1.05),
('nether',35.35,.42,.5,1.05,'k',1.2),('tales',62.98,.5,.5,1.05,'k',1.15),('trials',33.45,.45,.5,1.15,'k',1.15),('caves1',3.75,.23,.40,1.45,'k',1.45),('trials',40.95,.6,.45,1.15,'k',1.15),
('caves2',34.9,.6,.5,1.05,'k',1.15),('nether',27.12,.68,.5,1.35,'k',1.3),('trials',88.95,.28,.5,1.05,'k',1.05),('caves2',10.25,.72,.5,1.15,'k',1.25),('nether',23.42,.45,.55,1.45,'k',1.3),('caves2',59.43,.5,.5,1.05,'k',1.2),
('tales',54.95,.62,.5,1.12,'k',1.2)]
assert len(S0)==len(CUT); S=[(s[0],s[1],1,s[2],s[3],s[4],s[5],1,s[6]) for s in S0]; T=[(CUT[i],CUT[i+1] if i+1<len(CUT) else 18.1) for i in range(len(CUT))]
def load(f,ss,d): 
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{ss:.3f}','-t',f'{d:.3f}','-i',f's/{f}.mp4','-vf','fps=30,scale=1920:1080','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,1080,1920,3)
C={}
def frames(i):
    if i not in C:
        for k in [k for k in C if k<i-1]: del C[k]
        C[i]=load(S[i][0],S[i][1],(T[i][1]-T[i][0])*S[i][7]+.1)
    return C[i]
def lut(g):
    x=np.linspace(0,1,256)**(1/g); x=x+.16*(x-.5)*(1-(2*x-1)**2); return np.clip(x*255,0,255).astype(np.uint8)
LUT={s[8]:lut(s[8]) for s in S}
yy,xx=np.mgrid[-1:1:1080j,-1:1:1080j]; V=(1-.30*np.clip((xx**2+yy**2)-.5,0,1.5)/1.5); VIG=(cv2.merge([V.astype(np.float32)]*3)*255).astype(np.uint8)
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def warp(im,cx,cy,z,rot=0,dx=0,dy=0):
    h,w=im.shape[:2]; m=540*(abs(math.cos(rot))+abs(math.sin(rot)))/z; X=min(max(cx*w,m),w-m); Y=min(max(cy*h,m),h-m) if 2*m<=h else h/2
    c,s=math.cos(rot)*z,math.sin(rot)*z
    return cv2.warpAffine(im,np.float32([[c,-s,540-c*X+s*Y+dx],[s,c,540-s*X-c*Y+dy]]),(1080,1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
def grade(o,g):
    o=cv2.LUT(o,LUT[g]); G=cv2.cvtColor(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); o=cv2.addWeighted(o,1.22,G,-.22,0)
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(o,(270,270),interpolation=cv2.INTER_AREA),(0,0),9),(1080,1080)); b=cv2.LUT(b,GL); o=cv2.add(o,b)   # soft glow of the lights
    o=cv2.addWeighted(o,1.8,cv2.GaussianBlur(o,(0,0),1.2),-.8,0); return cv2.multiply(o,VIG,scale=1/255)
GL=np.clip((np.arange(256)-120)*.28,0,255).astype(np.uint8)
def xf(i,t):
    s=S[i]; a,b=T[i]; u=t-a; n=b-a; d=1 if i%2 else -1; x=min(1,max(0,u/n))
    z=s[5]*(1.02+.07*x) ; rot=d*(.022-.044*x)*(1 if s[2] else .5); dx=d*(-14+28*x); dy=0
    k=1-ease(u/.17); z*=1+(.15 if s[6]=='k' else .08)*k
    if i in(0,16): q=math.exp(-u*18)*10; dx+=q*math.sin(u*95); dy+=q*math.cos(u*80)
    return z,rot,dx,dy
def shot(i,t):
    s=S[i]; F=frames(i); im=F[min(len(F)-1,max(0,int((t-T[i][0])*s[7]*30+1e-3)))]
    q=[xf(i,t+k/FPS*.7) for k in(0,.25,.5,.75,1)]
    if abs(q[0][0]-q[-1][0])*540+abs(q[0][2]-q[-1][2])<2.2: return grade(warp(im,s[3],s[4],*q[0]),s[8])
    acc=np.zeros((1080,1080,3),np.uint16)
    for a in q: acc+=warp(im,s[3],s[4],*a)
    return grade((acc//5).astype(np.uint8),s[8])
I=None; CARD=MASK=None
def intro(t):
    """reference opening: a frozen frame, slow push, tilted bars that open until the drop"""
    global I
    if I is None: I=load('nether',S[0][1],.1)[0]
    x=t/D; z=S[0][5]*(.80+.22*x); o=grade(warp(I,.255,S[0][4],max(z,1.0),-.055*(1-x)+.022),S[0][8])
    dim=.8+.2*x; o=cv2.convertScaleAbs(o,alpha=dim)
    h=int(250*(1-x)**.8); tilt=int(46*(1-x)); m=np.full((1080,1080),255,np.uint8)
    if h>0:
        cv2.fillPoly(m,[np.int32([[0,0],[1080,0],[1080,h-tilt],[0,h+tilt]])],0,cv2.LINE_AA); cv2.fillPoly(m,[np.int32([[0,1080],[1080,1080],[1080,1080-h-tilt],[0,1080-h+tilt]])],0,cv2.LINE_AA)
    o=cv2.multiply(o,cv2.merge([m]*3),scale=1/255); f=1; return cv2.convertScaleAbs(o,alpha=f) if f<1 else o
def frame(t):
    global CARD,MASK
    if t<D-1e-4: return intro(t)
    i=max(k for k in range(len(S)) if T[k][0]<=t+1e-4); o=shot(i,t); a=T[i][0]
    if S[i][6]=='flash':
        f=.72*(1-ease((t-a)/.55))**.8*1
        if f>.01: o=cv2.addWeighted(o,1-f,np.full_like(o,235),f,0)
    if t>TE+.2:
        if CARD is None: CARD=endcard.card(o); MASK=endcard.mask()
        o=endcard.put(o,CARD,MASK,t,CARD0,DUR)
    return o
if __name__=='__main__':
    if sys.argv[1]=='-':
        L=[cv2.resize(frame(float(x)),(360,360),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]
        while len(L)%8: L.append(L[0]*0)
        cv2.imwrite('st.jpg',np.vstack([np.hstack(L[k:k+8]) for k in range(0,len(L),8)])); sys.exit()
    w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1080','-r',str(FPS),'-i','-','-i','mix2.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    for k in range(int(DUR*FPS)): w.stdin.write(cv2.cvtColor(frame(k/FPS),cv2.COLOR_BGR2RGB).tobytes())
    w.stdin.close(); w.wait()
