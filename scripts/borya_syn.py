import numpy as np, subprocess, math
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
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
    d.rounded_rectangle((90, 860, 990, 1010), radius=75, fill=(245, 245, 248))
    d.ellipse((130, 900, 190, 960), outline=(120, 120, 130), width=8); d.line((182, 952, 205, 975), fill=(120, 120, 130), width=8)
    k = min(len(q), int(t/1.9*len(q)) + 1); s = q[:k]
    f = ImageFont.truetype(FB, 64); d.text((230, 895), s, font=f, fill=(25, 25, 30))
    if int(t*3) % 2 == 0 or k < len(q):
        x = 230 + d.textlength(s, font=f) + 6; d.rectangle((x, 900, x+6, 975), fill=(25, 25, 30))
    im = im.resize((int(W*z), int(H*z))).crop((int(W*(z-1)/2), int(H*(z-1)/2), int(W*(z-1)/2)+W, int(H*(z-1)/2)+H))
    frames.append(im)
# S2 results grid 1.44 s
for n in range(int(1.44*FPS)):
    t = n/FPS; im = Image.new('RGB', (W, H), (238, 238, 242)); d = ImageDraw.Draw(im)
    for i in range(6):
        r, c = divmod(i, 2); x = 90 + c*470; y = 330 + r*470
        if t*8 < i: continue
        d.rounded_rectangle((x, y, x+430, y+430), radius=30, fill=(255, 255, 255), outline=(210, 210, 215), width=4)
        h = head(300, (-1)**i); im.paste(h, (x+65, y+40))
        d.text((x+150, y+350), 'Боря', font=ImageFont.truetype(FB, 50), fill=(30, 30, 35))
    frames.append(im)
# S3 code 3.26 s
lines = [('// новый друг', (110, 140, 120)), ('Friend borya = new Friend(', (220, 220, 230)), ('    "Боря"', (240, 210, 40)), (');', (220, 220, 230)),
         ('borya.setEyes(YELLOW);', (220, 220, 230)), ('borya.follow(player);', (220, 220, 230)), ('borya.protect(player);', (230, 90, 90))]
full = sum(len(s) for s, _ in lines)
for n in range(int(3.26*FPS)):
    t = n/FPS; im = Image.new('RGB', (W, H), (18, 18, 24)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FM, 54)
    shown = int(min(1, t/2.4)*full); y = 560; cnt = 0
    for i, (s, col) in enumerate(lines):
        d.text((40, y), f'{i+1:2d}', font=f, fill=(80, 80, 95))
        part = s[:max(0, min(len(s), shown - cnt))]; cnt += len(s)
        d.text((150, y), part, font=f, fill=col); y += 95
    z = 1 + 0.9*max(0, (t-2.5)/0.76)**2       # punch into "Боря" line
    cx, cy = 400, 560 + 2*95 + 30
    if z > 1:
        im = im.resize((int(W*z), int(H*z))); x0 = int(cx*z - W/2); y0 = int(cy*z - H/2); im = im.crop((x0, y0, x0+W, y0+H))
    frames.append(im)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', 'syn.mp4'], stdin=subprocess.PIPE)
for im in frames: p.stdin.write(np.asarray(im.convert('RGB')).tobytes())
p.stdin.close(); p.wait(); print(len(frames)/FPS)
