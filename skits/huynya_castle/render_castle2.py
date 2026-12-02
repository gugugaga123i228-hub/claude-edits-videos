import sys, math, json, numpy as np
sys.path.insert(0, '/home/claude/sklib'); sys.path.insert(0, '/home/claude/sk4')
from skitlib import *
from giant import draw_giant
TL = json.load(open('timeline.json')); SK = Skit(TL); LBY = {L['key']: L for L in SK.L}
# ---- audio fx (stronger) ----
def zap(d=1.5):
    n = int(d*SR); tt = np.arange(n)/SR
    return (0.6*np.sign(np.sin(2*np.pi*(1200 - 700*tt/d)*tt))*np.exp(-tt*1.0) + 0.25*np.random.RandomState(4).randn(n)*np.exp(-tt*2)).astype(np.float32)
def rumble(d=1.2, seed=3):
    n = int(d*SR); w = np.random.RandomState(seed).randn(n).astype(np.float32); w = np.convolve(w, np.ones(300)/300, 'same')*12
    return w*np.sin(np.pi*np.arange(n)/n)
L = LBY['LASER']; SK.add_fx(zap(), L['t0'], 0.5); SK.add_fx(thud(6), L['t0']+0.4, 1.2); SK.add_fx(thud(8), L['t0']+0.9, 1.2)
SK.add_fx(thud(9)*1.3, LBY['N1']['t0']-0.1, 1.0); SK.add_fx(rumble(2.5, 2), LBY['N1']['t0'], 0.7)
SK.add_fx(rumble(1.2, 5), LBY['G2']['t0']-0.4, 0.8); SK.add_fx(thud(12), LBY['G3']['t0']-0.3, 1.2); SK.add_fx(rumble(1.0, 7), LBY['G3']['t0']-0.2, 0.8)
hum = np.sin(2*np.pi*90*np.arange(int(1.5*SR))/SR).astype(np.float32)*np.linspace(0, 1, int(1.5*SR)).astype(np.float32)*0.5
SK.add_fx(hum, LBY['N2']['t0'], 0.6)
for k in range(5): SK.add_fx(whoosh(0.25, 20+k)*0.6, LBY['S6']['t0'] + 0.4 + k*0.18, 0.5)
tt = np.arange(int(4*SR))/SR; drone = (np.sin(2*np.pi*55*tt) + 0.5*np.sin(2*np.pi*82.5*tt))*0.15*(0.7 + 0.3*np.sin(2*np.pi*0.25*tt))
SK.mixdown(drone.astype(np.float32), 0.3)
OL = (16, 18, 28)
# ---- background: big hall canvas 1600x2600 ----
BW, BH = 1600, 2600; FLOOR = 1950
def make_hall():
    im = Image.new('RGB', (BW, BH)); d = ImageDraw.Draw(im)
    for y in range(BH):
        k = y/BH; d.line((0, y, BW, y), fill=(int(10+22*k), int(14+28*k), int(32+44*k)))
    # back wall bricks
    for y in range(200, FLOOR, 90):
        for x in range((y//90 % 2)*80, BW, 160): d.rectangle((x, y, x+156, y+86), outline=(22, 30, 58), width=3)
    # arches/windows
    for x in (250, 1350):
        d.rectangle((x-90, 500, x+90, 1100), fill=(8, 12, 30)); d.pieslice((x-90, 410, x+90, 590), 180, 360, fill=(8, 12, 30))
        d.line((x, 420, x, 1100), fill=(30, 40, 70), width=8); d.line((x-90, 760, x+90, 760), fill=(30, 40, 70), width=8)
        for s in range(6): d.point((x-60 + s*25, 520 + (s*37) % 200), fill=(200, 210, 255))
    # pillars
    for x in (80, 480, 1120, 1520):
        g = Image.new('RGB', (130, FLOOR-150)); gd = ImageDraw.Draw(g)
        for i in range(130): v = int(40 + 35*math.sin(i/130*math.pi)); gd.line((i, 0, i, FLOOR), fill=(v-10, v, v+30))
        im.paste(g, (x-65, 150)); d.rectangle((x-80, 150, x+80, 210), fill=(55, 70, 110), outline=OL, width=6); d.rectangle((x-80, FLOOR-60, x+80, FLOOR), fill=(55, 70, 110), outline=OL, width=6)
    # floor perspective
    d.rectangle((0, FLOOR, BW, BH), fill=(30, 40, 72))
    vp = (BW/2, 900)
    for i in range(-12, 13):
        x = BW/2 + i*260; d.line((x, BH, vp[0] + (x - vp[0])*0.08 + (vp[0]-vp[0]), FLOOR), fill=(22, 30, 56), width=5)
    for j in range(8):
        y = FLOOR + (BH-FLOOR)*(j/8)**1.6; d.line((0, y, BW, y), fill=(22, 30, 56), width=4)
    # red carpet
    d.polygon([(BW/2-110, FLOOR), (BW/2+110, FLOOR), (BW/2+420, BH), (BW/2-420, BH)], fill=(110, 25, 35))
    d.line([(BW/2-110, FLOOR), (BW/2-420, BH)], fill=(200, 160, 60), width=8); d.line([(BW/2+110, FLOOR), (BW/2+420, BH)], fill=(200, 160, 60), width=8)
    return im
HALL = make_hall()
TORCH = [(300, 1250), (1300, 1250), (80, 900), (1520, 900)]
def torches(im, n, ox, oy, sc, lit=1.0):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i, (x, y) in enumerate(TORCH):
        X = (x-ox)*sc; Y = (y-oy)*sc; f = 0.85 + 0.15*math.sin(n*0.9 + i*2) + 0.05*math.sin(n*2.3 + i)
        r = 260*sc*f*lit
        d.ellipse((X-r, Y-r, X+r, Y+r), fill=(70, 120, 255, int(60*lit)))
    ov = ov.filter(ImageFilter.GaussianBlur(40)); im = Image.alpha_composite(im.convert('RGBA'), ov); d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(TORCH):
        X = (x-ox)*sc; Y = (y-oy)*sc; f = 0.85 + 0.15*math.sin(n*0.9 + i*2)
        d.rectangle((X-10*sc, Y, X+10*sc, Y+80*sc), fill=(70, 55, 40))
        fl = 40*sc*f; d.polygon([(X-fl*0.6, Y), (X, Y-fl*2), (X+fl*0.6, Y)], fill=(120, 190, 255)); d.polygon([(X-fl*0.3, Y), (X, Y-fl*1.1), (X+fl*0.3, Y)], fill=(230, 245, 255))
    return im.convert('RGB')
DUST = np.random.RandomState(1).rand(60, 3)
def dust(im, n):
    d = ImageDraw.Draw(im)
    for i, (x, y, s) in enumerate(DUST):
        X = (x*W + n*(0.6 + s)) % W; Y = (y*H - n*(0.4 + s*0.6)) % H; r = 2 + 3*s
        d.ellipse((X-r, Y-r, X+r, Y+r), fill=(140, 160, 210))
    return im
VIG = None
def vignette(im):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx-W/2)/(W*0.75))**2 + ((yy-H/2)/(H*0.7))**2)
        VIG = np.clip(1.15 - 0.55*r**2, 0.35, 1)[..., None].astype(np.float32)
    return Image.fromarray((np.asarray(im).astype(np.float32)*VIG).astype(np.uint8))
def throne(d, ox, oy, sc):
    X = lambda x: (x-ox)*sc; Y = lambda y: (y-oy)*sc
    d.polygon([(X(380), Y(1960)), (X(380), Y(700)), (X(560), Y(520)), (X(800), Y(380)), (X(1040), Y(520)), (X(1220), Y(700)), (X(1220), Y(1960))], fill=(36, 48, 86), outline=OL)
    d.line([(X(380), Y(700)), (X(560), Y(520)), (X(800), Y(380)), (X(1040), Y(520)), (X(1220), Y(700))], fill=(200, 160, 60), width=int(12*sc))
    d.rectangle((X(300), Y(1560), X(1300), Y(1700)), fill=(48, 62, 104), outline=OL, width=int(10*sc))
    for x in (300, 1180): d.rectangle((X(x), Y(1200), X(x+120), Y(1960)), fill=(48, 62, 104), outline=OL, width=int(10*sc))
_gc = {}
def giant_img(arm, leg, eyes, mouth, head=0.0, smile=False, h=1700):
    k = (round(arm, 2), round(leg, 2), round(eyes, 2), mouth, round(head, 1), smile, h)
    if k not in _gc:
        if len(_gc) > 120: _gc.clear()
        g = draw_giant(arm, leg, eyes, mouth, head, smile); _gc[k] = g.resize((int(1400*h/2000), h), Image.LANCZOS)
    return _gc[k]
# world coords: giant placed centered x=800, top y=300, height 1700 (bottom 2000 ~ floor)
def scene(n, cam=(800, 1300, 1.0), giant=None, chars=None, hx=None, shake=0.0, lit=1.0, extra=None):
    cx, cy, z = cam; sc = 0.74*max(1.0, z)
    ox = cx - W/(2*sc); oy = cy - H/(2*sc)
    if shake: ox += shake*14*math.sin(n*2.1)/sc; oy += shake*10*math.cos(n*1.7)/sc
    ox = max(0, min(BW - W/sc - 1, ox)); oy = max(0, min(BH - H/sc - 1, oy))
    bg = HALL.crop((int(ox), int(oy), int(ox + W/sc), int(oy + H/sc))).resize((W, H), Image.BILINEAR)
    if lit < 1: bg = Image.blend(Image.new('RGB', (W, H), (5, 6, 14)), bg, 0.35 + 0.65*lit)
    d = ImageDraw.Draw(bg); throne(d, ox, oy, sc)
    im = torches(bg, n, ox, oy, sc, lit)
    if giant is not None:
        g = giant_img(*giant); gs = g.resize((max(2, int(g.width*sc)), max(2, int(g.height*sc))), Image.BILINEAR)
        im.paste(gs, (int((800 - g.width/2 - ox)*sc), int((300 - oy)*sc)), gs)
    if chars:
        for (kind, who, x, y, h, kw) in chars:   # world feet pos x,y; height h (world)
            if kind == 'P':
                sp = sprite(who, kw.get('m', 0), kw.get('b', 0), kw.get('e', 'normal'), kw.get('look', 1), 'none', max(10, int(h*sc)))
            else:
                sp = sprite2('C', kw.get('m', 0), kw.get('b', 0), kw.get('e', 'smug'), (kw.get('tilt', 0), None), max(10, int(h*sc)))
            if kw.get('rot'): sp = sp.rotate(kw['rot'], expand=True)
            im.paste(sp, (int((x - ox)*sc - sp.width/2), int((y - oy)*sc - sp.height + kw.get('dy', 0))), sp)
    if extra: im = extra(im, ox, oy, sc)
    return vignette(dust(im, n))
def P(who, n, spk, x, y=2150, h=560, e='normal', look=1, walk=0.0, rot=0):
    m = SK.ml(who, n) if spk == who else 0
    dy = -abs(14*math.sin(n*0.55))*walk if walk else (-3*math.sin(n*0.12))
    return ('P', who, x, y, h, dict(m=m, b=bl(n, 0 if who == 'G' else 50), e=e, look=look, dy=dy, rot=rot))
def Hh(n, spk, x, y=2150, h=640, e='smug', walk=0.0):
    m = SK.ml('H', n) if spk == 'H' else 0
    return ('C', 'H', x, y, h, dict(m=m, b=bl(n, 20, 89), e=e, tilt=int(10*math.sin(n*0.6)*walk + 4*math.sin(n*0.1)), dy=-abs(16*math.sin(n*0.6))*walk))
def ease(x): x = max(0, min(1, x)); return x*x*(3-2*x)
def cu(n, who, spk, expr, lt, look=1, red=0.0):
    bg = HALL.crop((300, 1100, 1300, 2700)).resize((W, H)).filter(ImageFilter.GaussianBlur(7))
    bg = torches(bg, n, 300, 1100, W/1000*0.0001, 0.0)
    c = sprite(who, SK.ml(who, n) if spk == who else 0, bl(n, 0 if who == 'G' else 50), expr, look, 'none', 2500)
    z = 1 + 0.04*lt
    bob = int(6*math.sin(n*0.5)) if spk == who and SK.ml(who, n) else 0
    c2 = c.resize((int(c.width*z), int(c.height*z))); bg.paste(c2, (int(W/2 - c2.width/2), int(330*z) + bob), c2)
    if red: bg = Image.blend(bg, Image.new('RGB', (W, H), (255, 30, 30)), red*(0.15 + 0.1*math.sin(n*1.3)))
    return vignette(dust(bg, n))
def cuH(n, spk, lt, e='smug'):
    bg = HALL.crop((300, 1100, 1300, 2700)).resize((W, H)).filter(ImageFilter.GaussianBlur(7))
    c = sprite2('C', SK.ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), e, (int(8*math.sin(n*0.12)), None), 3300)
    bg.paste(c, (int(W/2 - c.width/2), 120 + int(8*math.sin(n*0.2))), c); return vignette(dust(bg, n))
def group(n, spk, lt, ge='normal', se='normal', walk_in=None, look_up=False):
    xs = (520, 760, 1080)
    if walk_in is not None:
        k = ease(walk_in); xs = tuple(x - 700*(1-k) for x in xs); wk = 1 if walk_in < 1 else 0
    else: wk = 0
    ch = [P('G', n, spk, xs[0], e=ge, walk=wk), P('S', n, spk, xs[1], e=se, look=-1, walk=wk), Hh(n, spk, xs[2], walk=wk)]
    return ch
def cam_lerp(a, b, k): k = ease(k); return tuple(a[i] + (b[i]-a[i])*k for i in range(3))
def title(lt):
    im = rays(lt, (30, 40, 90), (15, 20, 50)); d = ImageDraw.Draw(im)
    g = sprite('G', 0, 0, 'normal', 1, 'none', 1000); s = sprite('S', 0, 0, 'angry', -1, 'none', 1000); hh = sprite2('C', 2, 0, 'normal', (int(8*math.sin(lt*3)), None), 1150)
    off = int(150*max(0, 1-lt*3)); gi = giant_img(0, 0, min(1, lt), 0, 0, False, 1300)
    im.paste(gi, (int(W/2 - gi.width/2), 700 + int(40*math.sin(lt))), gi)
    im.paste(g, (-150-off, 900), g); im.paste(s, (W-s.width+150+off, 900), s); im.paste(hh, (int(W/2-hh.width/2), 900+off), hh)
    text_c(d, 'ГОША, САНЯ', 360, 110, (120, 230, 130)); text_c(d, 'И ХУЙНЯ', 490, 130, (200, 140, 255)); text_c(d, 'ХУЙНЯ ПОКРУПНЕЕ', 650, 70, (255, 240, 160), 7)
    return im
def lasers_fx(n, lt, eyes_world):
    def f(im, ox, oy, sc):
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        tx = 500 + 600*math.sin(lt*2.6); ty = 2200
        for (x, y) in eyes_world:
            p0 = ((x-ox)*sc, (y-oy)*sc); p1 = ((tx-ox)*sc, (ty-oy)*sc)
            d.line(p0 + p1, fill=(255, 40, 30, 255), width=int(40*sc))
        glow = ov.filter(ImageFilter.GaussianBlur(18)); im = Image.alpha_composite(im.convert('RGBA'), glow); im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
        for (x, y) in eyes_world: d.line(((x-ox)*sc, (y-oy)*sc, (tx-ox)*sc, (ty-oy)*sc), fill=(255, 230, 220), width=int(10*sc))
        for k in range(14):
            a = k*0.45 + lt*9; r = 40 + 50*((k*7 + n) % 5)/5
            X = (tx-ox)*sc + r*math.cos(a)*sc; Y = (ty-oy)*sc + r*0.5*math.sin(a)*sc
            d.ellipse((X-10, Y-10, X+10, Y+10), fill=(255, 200, 60))
        return im.convert('RGB')
    return f
EYES_W = [(800 - 100*1700/2000*1.0*0.85, 300 + 410*0.85), (800 + 100*0.85, 300 + 410*0.85)]
def hearts(lt):
    def f(im, ox, oy, sc):
        d = ImageDraw.Draw(im)
        for k in range(6):
            y = (2000 - (lt*300 + k*140) % 700 - oy)*sc; x = (850 + 120*math.sin(lt*2 + k) - ox)*sc
            d.text((x, y), '♥', font=font(int(90*sc)), fill=(255, 90, 130))
        return im
    return f
def dinner(n, lt, spk, salt=False):
    im = Image.new('RGB', (W, H), (40, 20, 18)); d = ImageDraw.Draw(im)
    for x in range(0, W, 120): d.line((x, 0, x, 700), fill=(52, 28, 22), width=10)
    g = giant_img(0.0 if not salt else 0.0, 0, 1.0, SK.ml('N', n) if spk == 'N' else 0, 0.3*math.sin(lt), True, 1900)
    im.paste(g, (int(W/2 - g.width/2), -80), g)
    d = ImageDraw.Draw(im)
    d.polygon([(-100, 1050), (W+100, 1050), (W+300, H), (-300, H)], fill=(120, 70, 40), outline=OL)  # table
    d.polygon([(-100, 1050), (W+100, 1050), (W+300, H), (-300, H)], fill=(235, 230, 220))           # tablecloth
    for k in range(5): d.line((-100 + k*320, 1050, -300 + k*420, H), fill=(210, 205, 195), width=6)
    for x in (140, 940):
        d.rectangle((x-25, 820, x+25, 1080), fill=(240, 230, 200), outline=OL, width=6)
        f = 1 + 0.15*math.sin(n*0.8 + x); d.ellipse((x-18*f, 760-30*f, x+18*f, 820), fill=(255, 190, 70)); d.ellipse((x-9, 780, x+9, 815), fill=(255, 250, 220))
    d.ellipse((140, 1180, 940, 1720), fill=(250, 250, 248), outline=OL, width=12); d.ellipse((230, 1240, 850, 1660), outline=(205, 205, 215), width=8)
    for (lx, ly, col) in ((330, 1560, (60, 160, 60)), (700, 1580, (60, 160, 60)), (520, 1610, (220, 60, 50)), (420, 1600, (240, 200, 60))): d.ellipse((lx-45, ly-28, lx+45, ly+28), fill=col, outline=OL, width=5)
    for who, x in (('G', 400), ('S', 680)):
        sp = sprite(who, SK.ml(who, n) if spk == who else 0, bl(n, 0 if who == 'G' else 50), 'normal', 1 if who == 'G' else -1, 'none', 520)
        im.paste(sp, (x - sp.width//2, 1110 + int(4*math.sin(n*0.4 + x))), sp); d = ImageDraw.Draw(im)
        d.polygon([(x-70, 1225), (x+70, 1225), (x, 1330)], fill=(255, 255, 255), outline=OL)
    # cutlery
    d.rounded_rectangle((40, 1150, 80, 1800), radius=15, fill=(200, 200, 210), outline=OL, width=6)
    for k in range(4): d.rectangle((30 + k*18, 1050, 40 + k*18, 1160), fill=(200, 200, 210), outline=OL)
    d.rounded_rectangle((1000, 1100, 1045, 1800), radius=20, fill=(200, 200, 210), outline=OL, width=6)
    hh = sprite2('C', SK.ml('H', n) if spk == 'H' else 1, 0, 'smug', (int(5*math.sin(n*0.2)), None), 800)
    im.paste(hh, (W - hh.width + 160, 1250), hh)
    if salt:
        k = min(1, lt/0.6); d = ImageDraw.Draw(im); sx, sy = 560, int(380 + 300*k)
        sh = Image.new('RGBA', (180, 260), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle((20, 40, 160, 250), radius=30, fill=(240, 240, 245), outline=OL, width=8); sd.rounded_rectangle((35, 0, 145, 60), radius=20, fill=(180, 180, 190), outline=OL, width=8)
        sd.text((55, 120), 'СОЛЬ', font=font(34), fill=OL)
        sh = sh.rotate(160 + 15*math.sin(n*1.5), expand=True); im.paste(sh, (sx - sh.width//2, sy - sh.height//2), sh); d = ImageDraw.Draw(im)
        if k >= 1:
            for q in range(70):
                px = 560 + ((q*53 + n*7) % 260) - 130; py = sy + 120 + ((q*97 + n*31) % 700)
                d.ellipse((px-4, py-4, px+4, py+4), fill=(255, 255, 255))
    return vignette(im)
def hand_close(n, lt, spk):
    a = ease((lt-0.2)/0.9)
    def ex(im, ox, oy, sc): return im
    im = scene(n, (1230, 1080, 2.2), giant=(a, 0, 0, 0), shake=0.5 if 0.2 < lt < 1.1 else 0)
    return im
PLAN = {'S0': ['wide', 'cuS'], 'G0': ['cuG', 'door'], 'H0': ['cuH', 'wide'], 'S1': ['cuS', 'cuH'], 'G1': ['cuG', 'low'],
        'S2': ['cuS', 'low', 'cuS'], 'S3': ['cuS', 'room'], 'G4': ['cuGr', 'roomE', 'cuGr'], 'S5': ['cuS', 'hug2'], 'G5': ['cuG', 'grab']}
CAM_DOOR = (800, 1700, 1.7); CAM_ROOM = (800, 1300, 1.0); CAM_LOW = (800, 1000, 1.25)
def frame(n, t):
    L = SK.line_at(t); lt = max(0, t - L['t0']); key = L['key']; dur = L['t1'] - L['t0']
    spk = L['who'] if L['who'] in 'GSHN' else None
    if key == 'N0':
        if lt < 2.4: return title(lt)
        return scene(n, cam_lerp((800, 1800, 1.9), CAM_DOOR, (lt-2.4)/2.5), giant=None, chars=group(n, spk, lt, walk_in=(lt-2.4)/2.2), lit=0.45)
    if key == 'N1':
        k = lt/max(1, dur); return scene(n, cam_lerp((800, 1900, 1.75), CAM_ROOM, k*1.2), giant=(0, 0, 0, 0), chars=group(n, spk, lt, ge='normal', se='normal'), lit=0.3 + 0.7*ease(k*1.5), shake=0.4 if k < 0.3 else 0)
    if key == 'G2': return hand_close(n, lt, spk)
    if key == 'G3':
        lg = ease(lt/0.5) if lt < 1.2 else ease(1 - (lt-1.2)/0.5)
        return scene(n, CAM_ROOM, giant=(0, lg, 0, 0), chars=group(n, spk, lt, ge='angry'), shake=1.0 if lt < 1.0 else 0)
    if key == 'N2':
        e = ease(lt/1.2); return scene(n, cam_lerp((800, 1100, 1.35), (800, 760, 3.5), lt/2.0), giant=(0, 0, e, 0))
    if key == 'S4':
        if lt < 0.7: return scene(n, CAM_ROOM, giant=(0, 0, 1, 2), chars=group(n, spk, lt, se='angry'), shake=0.5)
        return cu(n, 'S', spk, 'angry', lt, -1, red=1.0)
    if key == 'LASER':
        duck = lt > 0.25
        ch = [P('G', n, None, 520 - 80*min(1, lt*2), 2150, 560, 'normal', 1, rot=90 if duck else 0), P('S', n, None, 760 + 60*min(1, lt*2), 2150, 560, 'normal', -1, rot=-90 if duck else 0), Hh(n, None, 1080)]
        return scene(n, CAM_ROOM, giant=(0, 0, 1, 3), chars=ch, shake=1.0, extra=lasers_fx(n, lt, EYES_W))
    if key == 'H1':
        k = ease(lt/1.3); hx = 1080 - 230*k
        ch = [P('G', n, None, 520, e='normal'), P('S', n, None, 760, e='normal', look=-1), Hh(n, spk, hx, walk=1 if lt < 1.3 else 0)]
        return scene(n, CAM_ROOM, giant=(0, 0, 0.6, 0, 0.3*math.sin(lt*2), lt > 1.0), chars=ch, extra=hearts(lt) if lt > 1.2 else None)
    if key == 'H2': return cuH(n, spk, lt)
    if key == 'N3': return dinner(n, lt, spk)
    if key == 'S6': return dinner(n, lt, spk, salt=True)
    shots = PLAN[key]; k = min(len(shots)-1, int(lt/1.15)) if dur > 1.3 else 0; shot = shots[k]; lt2 = lt - k*1.15
    ge = 'angry' if key in ('G0', 'G4', 'G5') else 'normal'; se = 'angry' if key in ('S0', 'S1', 'S5') else 'normal'
    if shot == 'cuG': im = cu(n, 'G', spk, ge, lt2)
    elif shot == 'cuGr': im = cu(n, 'G', spk, ge, lt2, red=1.0)
    elif shot == 'cuS': im = cu(n, 'S', spk, se, lt2, -1)
    elif shot == 'cuH': im = cuH(n, spk, lt2)
    elif shot == 'wide': im = scene(n, CAM_DOOR, chars=group(n, spk, lt, ge, se), lit=0.45)
    elif shot == 'door': im = scene(n, cam_lerp(CAM_DOOR, (800, 1500, 2.2), lt2/1.2), chars=group(n, spk, lt, ge, se), lit=0.45)
    elif shot == 'low': im = scene(n, cam_lerp((800, 1100, 1.1), CAM_LOW, lt2/1.2), giant=(0, 0, 0, 0))
    elif shot == 'room': im = scene(n, CAM_ROOM, giant=(0, 0, 0, 0), chars=group(n, spk, lt, ge, se))
    elif shot == 'roomE': im = scene(n, CAM_ROOM, giant=(0, 0, 1, 2), chars=[P('G', n, spk, 440, rot=90), P('S', n, spk, 820, rot=-90), Hh(n, spk, 1080)], shake=0.4)
    elif shot == 'hug2': im = scene(n, CAM_ROOM, giant=(0, 0, 0.6, 0, 0.2, True), chars=[P('G', n, spk, 520), P('S', n, spk, 760, e='angry', look=-1), Hh(n, None, 850)], extra=hearts(lt))
    elif shot == 'grab':
        a = ease(lt2/0.8); im = scene(n, CAM_ROOM, giant=(a, 0, 1, 2, 0, False), chars=group(n, spk, lt, 'angry', 'angry'), shake=0.3)
    if shot.startswith('cu') and lt2 < 0.2: im = zoom(im, 1 + 0.07*(1 - lt2/0.2))
    return im
SK.render(frame, 'skit_castle2.mp4', preview=len(sys.argv) > 1, extra_ts=[LBY['N0']['t0']+3.5, LBY['N1']['t0']+0.5, LBY['N1']['t0']+3.0, LBY['G2']['t0']+1.2, LBY['LASER']['t0']+0.6, LBY['S6']['t0']+1.0])
