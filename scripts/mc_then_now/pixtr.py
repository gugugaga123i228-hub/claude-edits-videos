import cv2, numpy as np, subprocess
T = 21.79-13.5; FPS = 30; W = 1080
cap = cv2.VideoCapture('B.mp4'); fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(f)
n0 = int(round(T*FPS))
out = []
for i, f in enumerate(fr):
    d = (i - n0)/FPS
    if -0.35 <= d <= 0.35:
        k = 1 - abs(d)/0.35            # 0..1..0 peak at cut
        bs = int(2 + k**1.5*70)
        small = cv2.resize(f, (max(1, W//bs), max(1, W//bs)), interpolation=cv2.INTER_AREA)
        f = cv2.resize(small, (W, W), interpolation=cv2.INTER_NEAREST)
        if d >= 0:   # light bloom on reveal
            f = cv2.addWeighted(f, 1.0, cv2.GaussianBlur(f, (0, 0), 25), 0.5*k, 0)
    out.append(f)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{W}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', 'B2.mp4'], stdin=subprocess.PIPE)
for f in out: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
