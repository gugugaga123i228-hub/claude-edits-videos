import numpy as np, subprocess, math
from PIL import Image, ImageDraw, ImageFont
W = H = 1080; FPS = 30
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'; FM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def ease_out_back(x):
    x = max(0, min(1, x)); c1 = 1.70158; c3 = c1 + 1; return 1 + c3*(x-1)**3 + c1*(x-1)**2
def cat(sz, blink=False):
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = sz/400; K = (14, 12, 16)
    d.ellipse((110*s, 180*s, 300*s, 390*s), fill=K)                     # body
    d.arc((230*s, 200*s, 390*s, 400*s), 200, 340, fill=K, width=int(26*s))  # tail
    d.ellipse((120*s, 70*s, 290*s, 230*s), fill=K)                       # head
    d.polygon([(130*s, 120*s), (140*s, 20*s), (195*s, 85*s)], fill=K); d.polygon([(280*s, 120*s), (270*s, 20*s), (215*s, 85*s)], fill=K)
    for ex in (165, 245):
        if blink: d.line((ex*s-18*s, 150*s, ex*s+18*s, 150*s), fill=(240, 210, 40), width=int(6*s))
        else: d.ellipse((ex*s-20*s, 132*s, ex*s+20*s, 168*s), fill=(240, 210, 40)); d.ellipse((ex*s-5*s, 136*s, ex*s+5*s, 164*s), fill=K)
    return im
def grass(sz):
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = sz/400; rng = np.random.RandomState(3)
    top = [(200*s, 40*s), (370*s, 125*s), (200*s, 210*s), (30*s, 125*s)]; d.polygon(top, fill=(98, 170, 60))
    d.polygon([(30*s, 125*s), (200*s, 210*s), (200*s, 390*s), (30*s, 300*s)], fill=(134, 96, 67)); d.polygon([(370*s, 125*s), (200*s, 210*s), (200*s, 390*s), (370*s, 300*s)], fill=(110, 78, 54))
    d.polygon([(30*s, 125*s), (200*s, 210*s), (200*s, 250*s), (30*s, 165*s)], fill=(86, 150, 52)); d.polygon([(370*s, 125*s), (200*s, 210*s), (200*s, 250*s), (370*s, 165*s)], fill=(70, 128, 44))
    for _ in range(60):
        x, y = rng.randint(40, 360), rng.randint(220, 370); c = rng.randint(80, 150); d.rectangle((x*s, y*s, x*s+12*s, y*s+12*s), fill=(c, int(c*0.72), int(c*0.5)))
    return im
def head(sz, look=0):
    im = Image.new('RGB', (8, 8), (12, 10, 14)); p = im.load()
    for x in range(8): p[x, 0] = (24, 20, 26)
    for ex in (1, 5):
        for dx in (0, 1): p[ex+dx, 3] = (240, 210, 40); p[ex+dx, 4] = (240, 210, 40)
        p[ex + (1 if look > 0 else 0), 4] = (10, 10, 10)
    return im.resize((sz, sz), Image.NEAREST)
def txt(d, s, y, sz, fill=(20, 20, 24), alpha=1.0, cx=540):
    f = ImageFont.truetype(FB, sz); w = d.textlength(s, font=f); d.text((cx-w/2, y), s, font=f, fill=fill)
frames = []
for n in range(int(4.6*FPS)):
    t = n/FPS; im = Image.new('RGBA', (W, H), (250, 250, 252)); d = ImageDraw.Draw(im)
    if t < 4.0:
        k = ease_out_back((t-0.15)/0.5); cx = -300 + (300+290)*k if t < 0.65 else 290
        sc = 1.0 + 0.04*math.sin(t*3)
        c = cat(int(380*sc), blink=(1.6 < t < 1.75) or (3.1 < t < 3.22)); im.alpha_composite(c, (int(cx - c.width/2), int(560 - c.height/2)))
        if t > 1.0:
            a = min(1, (t-1.0)/0.3); txt(d, 'КОТ', 760, 64, (20, 20, 24), cx=290)
        if t > 2.4:
            k2 = ease_out_back((t-2.4)/0.35); s2 = int(150*k2)
            if s2 > 4: d.rectangle((540-s2/2, 545-s2/8, 540+s2/2, 545+s2/8), fill=(20, 20, 24)); d.rectangle((540-s2/8, 545-s2/2, 540+s2/8, 545+s2/2), fill=(20, 20, 24))
        if t > 2.85:
            k3 = ease_out_back((t-2.85)/0.4); g = grass(max(4, int(330*k3))); im.alpha_composite(g, (int(800 - g.width/2), int(545 - g.height/2)))
            if t > 3.2: txt(d, 'МАЙНКРАФТ', 760, 52, cx=800)
        if t > 3.55:
            k4 = min(1, (t-3.55)/0.45); ov = Image.new('RGBA', (W, H), (250, 250, 252, int(255*k4))); im.alpha_composite(ov)
    else:
        k = ease_out_back((t-4.0)/0.35); hs = max(8, int(520*k)); hh = head(hs, 1 if t > 4.3 else -1)
        im.paste(hh, (int(540 - hs/2), int(500 - hs/2))); 
        if t > 4.15: txt(d, 'БОРЯ', 800, 120)
    frames.append(im.convert('RGB'))
code = [('// новый мод', (110, 140, 120)), ('Friend borya = new Friend(', (220, 220, 230)), ('    name: "Боря",', (240, 210, 40)), ('    eyes: YELLOW', (220, 220, 230)), (');', (220, 220, 230))]
full = sum(len(s) for s, _ in code)
for n in range(int(1.2*FPS)):
    t = n/FPS; im = Image.new('RGB', (W, H), (18, 18, 24)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FM, 56)
    shown = int(min(1, t/0.85)*full); y = 330; cnt = 0
    for i, (s, col) in enumerate(code):
        d.text((40, y), f'{i+1}', font=f, fill=(80, 80, 95)); part = s[:max(0, min(len(s), shown-cnt))]; cnt += len(s)
        d.text((120, y), part, font=f, fill=col); y += 90
    z = 1 + 0.6*max(0, (t-0.85)/0.35)**2
    if z > 1:
        cx, cy = 420, 330 + 2*90 + 28; im = im.resize((int(W*z), int(H*z))); x0 = int(cx*z - W/2); y0 = int(cy*z - H/2); im = im.crop((x0, y0, x0+W, y0+H))
    frames.append(im)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', 'syn.mp4'], stdin=subprocess.PIPE)
for im in frames: p.stdin.write(np.asarray(im).tobytes())
p.stdin.close(); p.wait(); print(len(frames)/FPS)
