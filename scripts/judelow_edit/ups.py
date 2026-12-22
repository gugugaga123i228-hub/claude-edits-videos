import torch,sys,subprocess,numpy as np,cv2,time
from torch import nn; import torch.nn.functional as F
torch.set_num_threads(2)
class N(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__(); s.body=nn.ModuleList([nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)])
        for _ in range(nc): s.body+= [nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        s.body.append(nn.Conv2d(nf,3*up*up,3,1,1)); s.up=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return s.up(o)+F.interpolate(x,scale_factor=4,mode="nearest")
m=N(); m.load_state_dict(torch.load("up/g.pth",weights_only=True,map_location="cpu")["params"]); m.eval().to(memory_format=torch.channels_last)
src,ss,t,out=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
W,H=380,360
last=None
r=subprocess.Popen(["ffmpeg","-v","error","-ss",ss,"-i",src,"-t",t,"-vf","crop=380:360:130:0","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
w=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1140x1080","-r","30","-i","-","-c:v","libx264","-crf","12","-preset","veryfast","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
import os
BF='amx_bf16' in open('/proc/cpuinfo').read() or 'avx512_bf16' in open('/proc/cpuinfo').read()
def run(x):
    x=x.to(memory_format=torch.channels_last)
    if BF:
        with torch.autocast('cpu',torch.bfloat16): return m(x).float()
    return m(x)
n=0;t0=time.time()
with torch.inference_mode():
    while True:
        b=r.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        c=np.frombuffer(b,np.uint8).astype(np.int16)
        if last is not None and np.abs(c-last).mean()<0.35: w.stdin.write(o); n+=1; continue
        last=c
        x=torch.from_numpy(np.frombuffer(b,np.uint8).reshape(H,W,3).copy()).permute(2,0,1)[None].float()/255
        y=(run(x)[0].clamp(0,1)*255).byte().permute(1,2,0).numpy()
        o=cv2.resize(y,(1140,1080),interpolation=cv2.INTER_AREA).tobytes(); w.stdin.write(o); n+=1
        if n%20==0: print(n,time.time()-t0,flush=True)
w.stdin.close(); w.wait()
