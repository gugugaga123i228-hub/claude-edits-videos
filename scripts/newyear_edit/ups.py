import cv2,numpy as np,subprocess
exec(open('/home/claude/kn/up.py').read().split("from shots")[0])
c=cv2.VideoCapture('r.mp4'); w=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -crf 10 -preset veryfast -pix_fmt yuv420p u.mp4',shell=True,stdin=subprocess.PIPE)
with torch.inference_mode():
    while 1:
        ok,f=c.read()
        if not ok: break
        x=torch.from_numpy(cv2.resize(f,(288,512),interpolation=cv2.INTER_AREA)[...,::-1].copy()).permute(2,0,1)[None].float()/255
        with torch.autocast('cpu',torch.bfloat16): y=m(x.to(memory_format=torch.channels_last)).float()
        y=cv2.resize((y[0].clamp(0,1)*255).byte().permute(1,2,0).numpy(),(1080,1920),interpolation=cv2.INTER_AREA); b=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_CUBIC)[...,::-1]
        w.stdin.write(cv2.addWeighted(y,.72,b,.28,0).tobytes())
w.stdin.close(); w.wait(); print('done',flush=True)
