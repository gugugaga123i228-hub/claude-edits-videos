import cv2,numpy as np,math,subprocess,sys
sys.path[:0]=['/home/claude/claude-edits-videos/scripts','/home/claude/w4']; import endcard
F=60
class Src:
    def __init__(s): s.c={}
    def load(s,name,t0,L,bars=0):
        c=cv2.VideoCapture(f'/home/claude/w5/s/{name}.mp4'); fr=c.get(5); c.set(1,int(round(t0*fr))); im=[];q=[]
        for _ in range(int(L*fr)+3):
            ok,f=c.read()
            if not ok: break
            if f.shape[0]==720: f=cv2.resize(f,(1920,1080),interpolation=cv2.INTER_CUBIC)
            if bars: f=f[bars:1080-bars]
            im.append(f); q.append(cv2.resize(f,(64,36)).astype(int))
        d=[abs(x-y).mean() for x,y in zip(q,q[1:])]; ks=[k+1 for k,v in enumerate(d) if v>24]
        if ks: print(name,t0,'cut inside at',[round(t0+k/fr,2) for k in ks])
        t=[k for k in ks if k>len(im)*.6]
        return im[:t[0] if t else None],fr
def crop(f,cx,cy,z,W,sx=0,sy=0):
    h,w=f.shape[:2]; sc=h/W/z; hw=sc*W/2; X=np.clip((cx+sx)*w,hw,w-hw); Y=np.clip((cy+sy)*h,hw,h-hw)
    return cv2.warpAffine(f,np.float32([[sc,0,X-hw],[0,sc,Y-hw]]),(W,W),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
def writer(out,W,H,wav,DUR): return subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -i {wav} -t {DUR} -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart {out}",shell=True,stdin=subprocess.PIPE)
def sheet(frame,ts,out,w,h,C):
    o=[]
    for t in ts: x=cv2.resize(frame(t),(w,h),interpolation=cv2.INTER_AREA); cv2.putText(x,'%.2f'%t,(4,16),0,.5,(0,0,0),3); cv2.putText(x,'%.2f'%t,(4,16),0,.5,(0,255,255),1); o.append(x)
    while len(o)%C: o.append(o[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(o[i:i+C]) for i in range(0,len(o),C)]))
