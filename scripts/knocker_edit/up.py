import torch,sys,subprocess,numpy as np,cv2,time,glob,os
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
m=N(); m.load_state_dict(torch.load("/home/claude/jl/up/g.pth",weights_only=True,map_location="cpu")["params"]); m.eval().to(memory_format=torch.channels_last)
from shots import *
t0=time.time()
with torch.inference_mode():
    for nm,src,_,b,cx,cy,h in [q for q in S if not sys.argv[1:] or q[0] in sys.argv[1:]]:
        c=cv2.VideoCapture(f'c/{nm}.mkv'); fr=c.get(5); w=None; last=None; n=0
        lim=int((b*P+.10)*fr)+1 if nm!='z0' else 27
        while n<lim:
            ok,f=c.read()
            if not ok: break
            if last is None or np.abs(f.astype(np.int16)-last).mean()>.35:
                last=f.astype(np.int16); x=torch.from_numpy(f[...,::-1].copy()).permute(2,0,1)[None].float()/255; x=x.to(memory_format=torch.channels_last)
                with torch.autocast('cpu',torch.bfloat16): y=m(x).float()
                y=(y[0].clamp(0,1)*255).byte().permute(1,2,0).numpy(); o=cv2.resize(y,(1200,1200),interpolation=cv2.INTER_AREA if y.shape[0]>1200 else cv2.INTER_CUBIC).tobytes()
            if w is None: w=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1200x1200 -r {fr} -i - -c:v libx264 -crf 9 -preset veryfast -pix_fmt yuv420p c/{nm}_u.mp4',shell=True,stdin=subprocess.PIPE)
            w.stdin.write(o); n+=1
        w.stdin.close(); w.wait(); print(nm,n,round(time.time()-t0),flush=True)
