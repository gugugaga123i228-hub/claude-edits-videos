import cv2, numpy as np, subprocess, math
W = 1080; FPS = 30
cap = cv2.VideoCapture('v70.mp4'); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
NF = len(frames); SFPS = 30.0
def src(t):
    i = int(round(t*SFPS)); return frames[max(0, min(NF-1, i))]
def crop(f, y0):
    c = f[y0:y0+720, :]; return cv2.resize(c, (W, W), interpolation=cv2.INTER_CUBIC)
# segments: (out_start, out_end, src_start, src_end, y0, mode)
SEG = [(0.0, 5.4, 0.0, 8.1, 40, 'n'), (5.4, 6.2, 8.1, 9.7, 280, 'n'), (6.2, 7.85, 12.7, 14.35, 280, 'n'), (7.85, 9.0, 14.35, 15.5, 280, 'n'),
       (9.0, 10.16, 15.5, 35.4, 280, 'whip')]
# block cutout
b = cv2.imread('block.jpg'); bb = b.astype(np.float32)
alpha = 1 - np.clip((bb.min(2) - 225)/25, 0, 1)
mask = (alpha > 0.5).astype(np.uint8)*255; n, lab = cv2.connectedComponents(mask)
big = np.argmax([(lab == k).sum() if k else 0 for k in range(n)]); alpha = np.where(lab == big, alpha, 0)
alpha = cv2.GaussianBlur(alpha, (3, 3), 0)
BL = np.dstack([bb, alpha*255]).astype(np.float32)
# where is the block in the recording's last frame? find bright non-black bbox
last = crop(src(36.5), 280); g = last.max(2); ys, xs = np.nonzero(g > 40)
bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max(), ys.max(); print('block bbox', bx0, by0, bx1, by1)
def paste_block(base, cx, cy, h, ang):
    s = h/BL.shape[0]; M = cv2.getRotationMatrix2D((BL.shape[1]/2, BL.shape[0]/2), ang, s)
    M[0, 2] += cx - BL.shape[1]/2; M[1, 2] += cy - BL.shape[0]/2
    wb = cv2.warpAffine(BL, M, (W, W), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = wb[..., 3:4]/255; return base*(1-a) + wb[..., :3]*a
def ease(x): x = max(0, min(1, x)); return x*x*(3-2*x)
def frame(t):
    for (o0, o1, s0, s1, y0, mode) in SEG:
        if o0 <= t < o1:
            k = (t-o0)/(o1-o0); st = s0 + k*(s1-s0)
            if mode == 'whip':
                sp = (s1-s0)/(o1-o0)/FPS; acc = np.zeros((W, W, 3), np.float32)
                for j in range(8): acc += crop(src(st + sp*j/8), y0)
                f = acc/8
                # directional streak
                kk = np.zeros((1, 41), np.float32); kk[0] = 1/41; f = cv2.filter2D(f, -1, kk) if k < 0.85 else f
                return f
            return crop(src(st), y0).astype(np.float32)
    # block phase: 10.16 .. 12.06
    lt = t - 10.16
    base = crop(src(36.0), 280).astype(np.float32)
    h0 = by1 - by0; cx0 = (bx0 + bx1)/2; cy0 = (by0 + by1)/2
    base[by0-4:by1+4, bx0-4:bx1+4] = 0   # remove gallery block, replaced by cutout
    if lt < 0.3:
        return paste_block(base, cx0, cy0, h0, 0)
    k = ease((lt-0.3)/1.6)
    fade = np.clip(1 - k*1.4, 0, 1)
    out = base*fade
    h = h0*(1 + 9*k**1.8); ang = 18*math.sin(k*math.pi)*1.0 + 8*k
    cy = cy0 - 60*math.sin(k*math.pi)
    out = paste_block(out, cx0, cy, h, ang)
    if k > 0.6:
        z = (k-0.6)/0.4*0.25; acc = np.zeros_like(out)
        for j in range(8):
            s = 1 + z*j/8; M = np.float32([[s, 0, W/2*(1-s)], [0, s, W/2*(1-s)]]); acc += cv2.warpAffine(out, M, (W, W), borderMode=cv2.BORDER_REFLECT)
        out = acc/8
    return out
DUR = 12.06
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{W}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', 'intro.mp4'], stdin=subprocess.PIPE)
for n in range(int(DUR*FPS)): p.stdin.write(np.clip(frame(n/FPS), 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
