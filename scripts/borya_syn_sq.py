import numpy as np, subprocess, math
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1080, 30
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'; FM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def head(sz, look=0):
    im = Image.new('RGB', (8, 8), (12, 10, 14)); p = im.load()
    for x in range(8): p[x, 0] = (24, 20, 26)
    for ex in (1, 5):
        for dx in (0, 1): p[ex+dx, 3] = (240, 210, 40); p[ex+dx, 4] = (240, 210, 40)
        p[ex + (1 if look > 0 else 0), 4] = (10, 10, 10)
    p[3, 6] = (60, 30, 30); p[4, 6] = (60, 30, 30)
    return im.resize((sz, sz), Image.NEAREST)
def bg():
    a = np.zeros((H, W, 3), np.float32); k = np.linspace(0, 1, H)[:, None]
    a[:] = (np.array([10, 10, 18])*(1-k) + np.array([28, 22, 40])*k)[:, None, :][:, 0, :][:, None, :]
    return Image.fromarray(a.astype(np.uint8))
frames = []
# S1 search typing 2.56 s
q = 'мод боря майнкрафт'
for n in range(int(2.56*FPS)):
    t = n/FPS; im = bg(); d = ImageDraw.Draw(im); z = 1 + 0.04*t
    d.rounded_rectangle((90, 465, 990, 615), radius=75, fill=(245, 245, 248))
    d.ellipse((130, 505, 190, 565), outline=(120, 120, 130), width=8); d.line((182, 557, 205, 580), fill=(120, 120, 130), width=8)
    k = min(len(q), int(t/1.9*len(q)) + 1); s = q[:k]
    f = ImageFont.truetype(FB, 64); d.text((230, 500), s, font=f, fill=(25, 25, 30))
    if int(t*3) % 2 == 0 or k < len(q):
        x = 230 + d.textlength(s, font=f) + 6; d.rectangle((x, 505, x+6, 580), fill=(25, 25, 30))
    im = im.resize((int(W*z), int(H*z))).crop((int(W*(z-1)/2), int(H*(z-1)/2), int(W*(z-1)/2)+W, int(H*(z-1)/2)+H))
    frames.append(im)
# S2 results grid 1.44 s
for n in range(int(1.44*FPS)):
    t = n/FPS; im = Image.new('RGB', (W, H), (238, 238, 242)); d = ImageDraw.Draw(im)
    for i in range(6):
        r, c = divmod(i, 3); x = 45 + c*335; y = 170 + r*380
        if t*8 < i: continue
        d.rounded_rectangle((x, y, x+320, y+360), radius=30, fill=(255, 255, 255), outline=(210, 210, 215), width=4)
        h = head(240, (-1)**i); im.paste(h, (x+40, y+25))
        d.text((x+105, y+280), 'Боря', font=ImageFont.truetype(FB, 46), fill=(30, 30, 35))
    frames.append(im)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', 'syn_sq.mp4'], stdin=subprocess.PIPE)
for im in frames: p.stdin.write(np.asarray(im.convert('RGB')).tobytes())
p.stdin.close(); p.wait(); print(len(frames)/FPS)
