# match ref frames against sources: python match.py ref t0 t1 step src...
import sys,subprocess,numpy as np,os
W=48;H=27
def load(f,fps,crop=None,ss=None,t=None):
    vf=(crop+"," if crop else "")+f"fps={fps},scale={W}:{H}" 
    a=["ffmpeg","-v","error"]+(["-ss",str(ss)] if ss is not None else [])+(["-t",str(t)] if t else [])+["-i",f,"-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"]
    return np.frombuffer(subprocess.run(a,capture_output=True).stdout,np.uint8).reshape(-1,H,W,3)
ref,t0,t1,st=sys.argv[1],*map(float,sys.argv[2:5])
R=load(ref,1/st,ss=t0,t=t1-t0).astype(np.float32)
m=np.ones((H,W),bool); m[:6,:16]=0; m[-6:,-14:]=0; m[-7:,18:30]=0
def nz(x):
    x=x[:,m].reshape(len(x),-1); x=x-x.mean(1,keepdims=True); return x/(np.linalg.norm(x,axis=1,keepdims=True)+1e-3)
r=nz(R); best=[(-1,"",0)]*len(R)
for s in sys.argv[5:]:
    c=f"/tmp/m_{os.path.basename(s)}.npy"
    if not os.path.exists(c): np.save(c,load(s,6,"crop=ih:ih"))
    S=np.load(c)
    for i in range(0,len(S),2000):
        q=nz(S[i:i+2000].astype(np.float32)); C=r@q.T
        for k in range(len(r)):
            j=C[k].argmax()
            if C[k,j]>best[k][0]: best[k]=(C[k,j],s,(i+j)/6)
for k,b in enumerate(best): print("%.2f  %.3f %s %.2f"%(t0+k*st,*b))
