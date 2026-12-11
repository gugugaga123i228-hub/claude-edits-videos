# «Гоша, Саня и Хуйня» — урок физкультуры (канат, съеденный мяч, данк Гошей и Саней).
# Based on gosha_sanya_huynya_school/render3.py: a cut every ~1.1 s, close-ups, reactions.
import json, math, sys, subprocess, re
import numpy as np, librosa, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from chars import sprite, sprite2

W, H, FPS, SR = 1080, 1920, 30, 44100
TL = json.load(open('timeline.json')); LINES = TL['lines']; DUR = TL['dur']
PREVIEW = len(sys.argv) > 1 and sys.argv[1] == 'preview'
OUT = 'skit_huynya_gym.mp4'
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
def font(sz): return ImageFont.truetype(FB, sz)
BY = {L['key']: L for L in LINES}

# ---------- audio ----------
src = {f: librosa.load(f, sr=SR)[0] for f in ('g.wav', 's.wav', 'h.wav', 'n.wav')}
N = int((DUR+0.5)*SR); tracks = {k: np.zeros(N, np.float32) for k in 'GSHN'}; fx = np.zeros(N, np.float32)
def add(y, t, v=1.0):
    i = int(t*SR); k = min(len(y), N-i)
    if k > 0: fx[i:i+k] += y[:k]*v
def thud(seed=2, f=55, d=0.6):
    n = int(d*SR); tt = np.arange(n)/SR
    return (np.sin(2*np.pi*f*tt)*np.exp(-tt*7) + 0.4*np.random.RandomState(seed).randn(n)*np.exp(-tt*20)).astype(np.float32)
def whoosh(d=0.6, seed=1):
    n = int(d*SR); w = np.random.RandomState(seed).randn(n).astype(np.float32)
    w = np.convolve(w, np.ones(30)/30, 'same'); return w*np.sin(np.pi*np.arange(n)/n)**2*0.8
def whistle(d=0.7):
    tt = np.arange(int(d*SR))/SR; f = 2900 + 120*np.sign(np.sin(2*np.pi*28*tt))
    return (0.35*np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1, tt/0.02)*np.minimum(1, (d-tt)/0.05)).astype(np.float32)
def crunch(seed=4):
    n = int(0.35*SR); r = np.random.RandomState(seed); w = r.randn(n).astype(np.float32)
    env = np.zeros(n, np.float32)
    for k in range(6): s = int(k*0.05*SR); env[s:s+int(0.03*SR)] = 1 - 0.1*k
    return w*env*0.6
def crash(seed=5):
    n = int(1.2*SR); tt = np.arange(n)/SR; r = np.random.RandomState(seed)
    y = r.randn(n).astype(np.float32)*np.exp(-tt*4)*0.7
    for f in (1800, 2600, 3900): y += 0.15*np.sin(2*np.pi*f*tt)*np.exp(-tt*6)
    return y
for L in LINES:
    if L['who'] == 'EV': continue
    y = src[L['src']][int(L['a']*SR):int(L['b']*SR)]; i = int(L['t0']*SR)
    tracks[L['who']][i:i+len(y)] += y
add(thud(f=45, d=1.0), BY['N0']['t0'], 0.6)
add(whistle(), BY['N1']['t0'] - 0.1, 1.0)
add(thud(f=50), BY['N2']['t0'] - 0.1, 0.5); add(thud(f=50), BY['N3']['t0'] - 0.1, 0.5)
add(crunch(), BY['H3']['t0'] + 1.6, 1.0); add(crunch(7), BY['H2']['t0'] + 3.6, 0.7)
add(whistle(0.4), BY['N4']['t0'] - 0.1, 0.8)
D0 = BY['DUNK']['t0']
add(whoosh(0.7), D0, 1.0); add(whoosh(0.7, 3), D0 + 0.35, 1.0); add(crash(), D0 + 1.05, 1.0); add(thud(9, 40, 1.0), D0 + 1.05, 0.9)
add(thud(11, 60, 0.6), D0 + 1.9, 0.6)
mix = tracks['G'] + tracks['S'] + tracks['H'] + tracks['N']*0.95 + fx
mix = mix/np.max(np.abs(mix))*0.9; sf.write('mix.wav', mix, SR)
hop = SR//FPS
def rms(x):
    n = len(x)//hop; return np.sqrt((x[:n*hop].reshape(n, hop)**2).mean(1))
RMS = {}
for k, v in tracks.items():
    r = rms(v); m = np.percentile(r[r > 1e-4], 90) if (r > 1e-4).any() else 1; RMS[k] = r/m
def ml(who, n):
    r = RMS[who]; v = r[n] if n < len(r) else 0
    return 0 if v < 0.12 else 1 if v < 0.4 else 2 if v < 0.75 else 3
def bl(n, off, p=113): return int((n+off) % p < 4)

# ---------- gym set ----------
INK = (20, 18, 22)
def hoop(d, x0, y0, s=1.0, broken=0.0):
    bw, bh = int(300*s), int(210*s)
    d.rectangle((x0, y0, x0+bw, y0+bh), fill=(250, 250, 250), outline=INK, width=8)
    d.rectangle((x0+bw*0.3, y0+bh*0.45, x0+bw*0.7, y0+bh*0.9), outline=(220, 50, 40), width=8)
    rx0, rx1, ry = x0+bw*0.2, x0+bw*0.8, y0+bh
    ang = 35*broken
    if broken: ry += 40*broken
    d.ellipse((rx0, ry-18*s, rx1, ry+18*s), outline=(240, 110, 30), width=int(12*s))
    for k in range(6):
        x = rx0 + (rx1-rx0)*k/5
        d.line((x, ry, rx0 + (rx1-rx0)*(0.15+0.7*k/5), ry+120*s), fill=(245, 245, 245), width=4)
    return (rx0+rx1)/2, ry
def make_gym():
    im = Image.new('RGB', (W, H), (215, 225, 235)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 120), fill=(190, 200, 215))
    for x in (60, 420, 780): d.rectangle((x, 160, x+240, 330), fill=(180, 220, 250), outline=(245, 245, 245), width=12)
    for x in range(60, W, 360):
        for y in range(170, 330, 40): d.line((x, y, x+240, y), fill=(245, 245, 245), width=3)
    d.rectangle((0, 1080, W, 1130), fill=(60, 110, 170))
    d.rectangle((0, 1130, W, H), fill=(205, 140, 75)); d.line((0, 1130, W, 1130), fill=INK, width=8)
    for k in range(-6, 14): d.line((k*120, 1130, k*120 - 300, H), fill=(180, 115, 60), width=5)
    for y in (1300, 1500, 1730): d.line((0, y, W, y), fill=(180, 115, 60), width=3)
    d.ellipse((240, 1450, 840, 1700), outline=(250, 250, 250), width=10)
    # wall bars (шведская стенка)
    for x in (30, 230): d.rectangle((x, 400, x+22, 1130), fill=(190, 130, 70), outline=INK, width=4)
    for y in range(440, 1120, 70): d.rectangle((30, y, 252, y+16), fill=(210, 150, 85), outline=INK, width=3)
    hoop(d, 720, 430, 1.0)
    f = font(56); tw = d.textlength('СПОРТЗАЛ', font=f); d.text((540-tw/2, 30), 'СПОРТЗАЛ', font=f, fill=(40, 60, 110))
    return im
GYM = make_gym(); GYMB = GYM.filter(ImageFilter.GaussianBlur(5))
def rope(d, x, y0, y1, w=28):
    d.rectangle((x-w/2, y0, x+w/2, y1), fill=(200, 160, 90), outline=INK, width=4)
    for y in range(int(y0), int(y1), 40): d.line((x-w/2, y, x+w/2, y+22), fill=(150, 110, 55), width=5)
def ball(d, cx, cy, r):
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(240, 120, 30), outline=INK, width=8)
    d.line((cx-r, cy, cx+r, cy), fill=INK, width=6); d.line((cx, cy-r, cx, cy+r), fill=INK, width=6)
    d.arc((cx-r*1.6, cy-r, cx-r*0.3, cy+r), 300, 60, fill=INK, width=6); d.arc((cx+r*0.3, cy-r, cx+r*1.6, cy+r), 120, 240, fill=INK, width=6)
def crop_z(im, z, ox, oy): return im.resize((int(W*z), int(H*z))).crop((ox, oy, ox+W, oy+H))

def sh_line(n, spk, cfg):   # Гоша и Саня в строю
    im = GYMB.copy(); _, ge, se = cfg[:3]; h = 1600
    g = sprite('G', ml('G', n) if spk == 'G' else 0, bl(n, 0), ge, 1, 'none', h)
    s = sprite('S', ml('S', n) if spk == 'S' else 0, bl(n, 50), se, -1, 'none', h)
    im.paste(g, (-110, 330), g); im.paste(s, (W - s.width + 110, 330), s); return im
def sh_cu(n, who, spk, cfg, item=None, arm='none'):
    im = crop_z(GYMB, 1.3, 150, 250); _, ge, se = cfg[:3]; h = 2500
    e = ge if who == 'G' else se
    c = sprite(who, ml(who, n) if spk == who else 0, bl(n, 0 if who == 'G' else 50), e, 1 if who == 'G' else -1, arm, h)
    bob = int(6*math.sin(n*0.5)) if spk == who and ml(who, n) else 0
    im.paste(c, (int(W/2 - c.width/2), 300 + bob), c)
    if item == 'ball': ball(ImageDraw.Draw(im), W/2 + (-330 if who == 'S' else 330), 1500, 150)
    if item == 'muscle':   # «банки»: flexed arm bump
        d = ImageDraw.Draw(im)
        for k in (-1, 1): d.ellipse((W/2 + k*420 - 110, 1150, W/2 + k*420 + 110, 1330), fill=(46, 150, 80) if who == 'G' else (32, 32, 40), outline=INK, width=10)
    return im
def sh_creep(n, spk, cfg, item=None, ballp=None, ceil=False):
    im = crop_z(GYMB, 1.4, 200, 100)
    im = Image.blend(im, Image.new('RGB', (W, H), (40, 0, 10)), 0.35)
    he = cfg[3] if len(cfg) > 3 else 'normal'
    tilt = 10*math.sin(n*0.07) + (6*math.sin(n*0.9) if spk == 'H' and ml('H', n) >= 2 else 0)
    c = sprite2('C', ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), he, (int(tilt), item), 3300)
    im.paste(c, (int(W/2 - c.width/2), 120 + int(10*math.sin(n*0.13))), c)
    if ballp is not None: ball(ImageDraw.Draw(im), W/2, 900 - 40*ballp, 120*(1 - 0.5*ballp))
    return im
def sh_coach(n, spk):
    im = GYM.copy(); t = sprite2('T', ml('N', n) if spk == 'N' else 0, bl(n, 70), 'normal', None, 1900)
    x = int(W/2 - t.width/2) + 80; im.paste(t, (x, 300), t)
    d = ImageDraw.Draw(im); cx = W/2 + 80   # whistle on a cord
    d.line((cx-60, 660, cx, 820), fill=(220, 40, 40), width=8); d.line((cx+60, 660, cx, 820), fill=(220, 40, 40), width=8)
    d.rounded_rectangle((cx-40, 810, cx+40, 860), radius=18, fill=(200, 200, 210), outline=INK, width=6)
    return im
def sh_wide(n, spk, cfg):
    im = GYM.copy()
    t = sprite2('T', ml('N', n) if spk == 'N' else 0, bl(n, 70), 'normal', None, 1050); im.paste(t, (230, 330), t)
    c = sprite2('C', ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), 'normal', (int(8*math.sin(n*0.07)), None), 1650)
    im.paste(c, (int(W*0.62 - c.width/2), 90), c)
    g = sprite('G', ml('G', n) if spk == 'G' else 0, bl(n, 0), cfg[1], 1, 'none', 900)
    s = sprite('S', ml('S', n) if spk == 'S' else 0, bl(n, 50), cfg[2], -1, 'none', 900)
    im.paste(g, (20, 1000), g); im.paste(s, (W - s.width - 20, 1000), s); return im
def sh_rope(n, spk, lt):    # Гоша на канате, сползает
    im = GYMB.copy(); d = ImageDraw.Draw(im); rope(d, 540, 0, 1500)
    d.rectangle((300, 1480, 780, 1560), fill=(70, 100, 160), outline=INK, width=6)   # mat
    h = 1350; g = sprite('G', ml('G', n) if spk == 'G' else 0, bl(n, 0), 'angry', 1, 'throw', h)
    hx = 330*h/2000; slip = 25*math.sin(n*0.6) + min(120, 40*lt)
    im.paste(g, (int(540 - g.width/2 - hx), int(-60 + slip)), g)
    d = ImageDraw.Draw(im); d.text((690, 1600), '0.5 м', font=font(70), fill=(255, 255, 255), stroke_width=8, stroke_fill=INK)
    return im
def sh_ceiling(n, spk):     # Хуйня на потолке вверх ногами
    im = GYM.copy(); d = ImageDraw.Draw(im); rope(d, 540, 0, 1450)
    c = sprite2('C', ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), 'smug', (int(8*math.sin(n*0.1)), None), 1500).rotate(180)
    im.paste(c, (int(540 - c.width/2 + 60), -80), c)
    d = ImageDraw.Draw(im); sx, sy = 300, 140 + 30*math.sin(n*0.2)   # spider
    if spk != 'H' or n/FPS - BY['H2']['t0'] < 3.4:
        d.line((sx, 0, sx, sy), fill=INK, width=3); d.ellipse((sx-22, sy-18, sx+22, sy+18), fill=INK)
        for k in (-1, 1):
            for j in range(4): d.line((sx, sy, sx+k*50, sy-20+j*14), fill=INK, width=4)
    g = sprite('G', ml('G', n) if spk == 'G' else 0, 0, 'angry', 1, 'none', 800); im.paste(g, (40, 1150), g)
    s = sprite('S', ml('S', n) if spk == 'S' else 0, 0, 'angry', -1, 'none', 800); im.paste(s, (W - s.width - 40, 1150), s)
    return im

# ---------- inserts / cards ----------
def text_c(d, s, y, sz, fill=(255, 255, 255), stroke=10):
    f = font(sz); w = d.textlength(s, font=f)
    while w > 1000: sz -= 6; f = font(sz); w = d.textlength(s, font=f)
    d.text(((W-w)/2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(15, 12, 18))
def rays(t, c1, c2, rot=0.3):
    im = Image.new('RGB', (W, H), c2); d = ImageDraw.Draw(im); cx, cy = W/2, H*0.5
    for k in range(18):
        a0 = t*rot + k*2*math.pi/18; a1 = a0 + math.pi/18
        d.polygon([(cx, cy), (cx+3000*math.cos(a0), cy+3000*math.sin(a0)), (cx+3000*math.cos(a1), cy+3000*math.sin(a1))], fill=c1)
    return im
def card_title(lt):
    im = rays(lt, (30, 90, 150), (20, 55, 100)); d = ImageDraw.Draw(im)
    g = sprite('G', 0, 0, 'angry', 1, 'none', 1000); s = sprite('S', 0, 0, 'smug', -1, 'none', 1000); hh = sprite2('C', 2, 0, 'normal', (int(8*math.sin(lt*3)), None), 1150)
    off = int(150*max(0, 1-lt*3))
    im.paste(g, (-150-off, 900), g); im.paste(s, (W-s.width+150+off, 900), s); im.paste(hh, (int(W/2-hh.width/2), 780+off), hh)
    text_c(d, 'ГОША, САНЯ', 520, 110, (120, 230, 130)); text_c(d, 'И ХУЙНЯ', 650, 130, (200, 140, 255))
    text_c(d, 'УРОК ФИЗКУЛЬТУРЫ', 820, 64, (255, 240, 160), 7)
    if lt > 3.6: ball(ImageDraw.Draw(im), W/2, 1750 - 300*abs(math.sin((lt-3.6)*5)), 70)
    return im
def card_rope(lt):
    im = rays(lt, (200, 70, 40), (140, 40, 25), 0.4); d = ImageDraw.Draw(im)
    rope(d, 540, 0, 700, 40)
    text_c(d, 'НОРМАТИВ №1', 760, 130); text_c(d, 'КАНАТ', 930, 190, (255, 240, 150)); return im
def journal(lt):
    im = Image.new('RGB', (W, H), (50, 60, 120)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((100, 380, 980, 1560), radius=30, fill=(245, 245, 235), outline=INK, width=10)
    for y in range(500, 1520, 90): d.line((140, y, 940, y), fill=(170, 190, 230), width=4)
    d.text((150, 410), 'ЖУРНАЛ: ФИЗРА', font=font(60), fill=(20, 20, 60))
    rows = [('ХУЙНЯ', '5', 0.0), ('ГОША', '2', 1.6), ('САНЯ', '—', 2.6)]
    for k, (nm, mk, ts) in enumerate(rows):
        y = 600 + k*260; d.text((170, y), nm, font=font(90), fill=(20, 20, 60))
        if lt > ts:
            z = 1 + 0.6*max(0, 1 - (lt-ts)/0.25); f = font(int(170*z))
            d.text((760 - 40*(z-1), y - 50 - 40*(z-1)), mk, font=f, fill=(220, 30, 40))
    if lt > 3.3: d.text((300, 1400), 'Дальше: баскетбол', font=font(56), fill=(220, 30, 40))
    return im
def dunk(lt):
    im = GYM.copy(); d = ImageDraw.Draw(im)
    br = min(1, max(0, (lt - 1.05)/0.3))
    d.rectangle((700, 400, 1080, 700), fill=(215, 225, 235))
    rx, ry = hoop(d, 720, 430, 1.0, br)
    c = sprite2('C', 3 if lt < 1.4 else 1, 0, 'smug', (int(-15 + 30*min(1, lt/0.8)), None), 1700)
    jump = -500*math.sin(math.pi*min(1, lt/1.4)); im.paste(c, (int(250 - c.width/2 + 260*min(1, lt/1.1)), int(260 + jump)), c)
    for who, dl, sgn in (('G', 0.0, 1), ('S', 0.3, -1)):
        u = min(1, max(0, (lt - dl)/0.85)); h = 620
        sp = sprite(who, 3, 0, 'angry', 1, 'none', h).rotate(-sgn*540*u, expand=True)
        if u < 1:
            x = 330 + (rx - 330)*u; y = 1100 + (ry - 1100)*u - 900*math.sin(math.pi*u)
        else:   # stuck in the ring: legs up
            sp = sprite(who, 3, 0, 'angry', 1, 'none', h).rotate(180, expand=True)
            x = rx + sgn*50 + 6*math.sin(lt*20); y = ry + 60 + 200*br
        im.paste(sp, (int(x - sp.width/2), int(y - sp.height/2)), sp)
    d = ImageDraw.Draw(im)
    if 1.05 < lt < 2.4: text_c(d, 'ДАНК!!!', 1250, 190, (255, 120, 40))
    if 1.05 < lt < 1.4:
        s = int(28*(1-(lt-1.05)/0.35)); im = im.transform(im.size, Image.AFFINE, (1, 0, s*math.sin(lt*90), 0, 1, s*math.cos(lt*70)))
    return im
def stuck(n, lt):
    im = crop_z(GYM, 1.8, 860, 650); d = ImageDraw.Draw(im)
    for who, k in (('G', -1), ('S', 1)):
        sp = sprite(who, ml('N', n) and 0, bl(n, 30 if who == 'G' else 0), 'angry', k, 'none', 1300).rotate(180 + k*8, expand=True)
        im.paste(sp, (int(W/2 + k*170 - sp.width/2), 250 + int(10*math.sin(n*0.4 + k))), sp)
    d = ImageDraw.Draw(im); d.ellipse((140, 780, 940, 900), outline=(240, 110, 30), width=26)
    text_c(d, 'ДО КОНЦА ЧЕТВЕРТИ', 1650, 72, (255, 240, 160), 8)
    return im
def card_final(lt):
    im = rays(lt, (255, 200, 40), (240, 120, 20), 0.5); d = ImageDraw.Draw(im)
    z = 1 + 0.12*min(1, lt/0.6); hh = sprite2('C', 1, 0, 'smug', (int(6*math.sin(lt*2)), 'medal'), int(1350*z))
    im.paste(hh, (int(W/2-hh.width/2), 200), hh)
    text_c(d, 'ЧЕМПИОНКА ШКОЛЫ', 1530, 96); text_c(d, 'ПО БАСКЕТБОЛУ', 1650, 90, (255, 255, 255)); text_c(d, 'ХУЙНЯ', 1770, 110, (200, 140, 255))
    return im

# ---------- captions ----------
def chunks(text, t0, t1):
    words = text.replace('—', '').split(); vow = lambda w: max(1, len(re.findall('[аеёиоуыэюяАЕЁИОУЫЭЮЯ]', w)))
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 2 or w[-1] in '.,!?…' or len(' '.join(cur)) > 14: groups.append(cur); cur = []
    if cur: groups.append(cur)
    tot = sum(vow(w) for g in groups for w in g); out, t = [], t0 + 0.05; span = t1 - t0 - 0.12
    for g in groups:
        dd = span*sum(vow(w) for w in g)/tot; out.append((t, t+dd, ' '.join(g).upper())); t += dd
    return out
CAPS = []
for L in LINES:
    if L['who'] != 'EV': CAPS += chunks(L['text'], L['t0'], L['t1'])
def caption(im, t):
    for a, b, s in CAPS:
        if a <= t < b:
            d = ImageDraw.Draw(im); f = font(84); w = d.textlength(s, font=f)
            while w > 1000: f = font(f.size-6); w = d.textlength(s, font=f)
            d.text(((W-w)/2, 230), s, font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(10, 8, 12)); return

# ---------- shot plan (a cut every ~1.1 s inside each line) ----------
PLAN = {
 'N1': ['coach', 'line', 'coach', 'wide'], 'H0': ['creep', 'wide', 'creep'], 'G0': ['cuG', 'creep', 'cuG', 'line'],
 'S0': ['cuS', 'cuG', 'cuS', 'line', 'cuS'], 'G1': ['cuG', 'cuS', 'cuGm', 'line', 'cuGm'],
 'G2': ['rope', 'rope', 'cuGt', 'rope'], 'S1': ['cuS', 'rope', 'cuS'], 'H1': ['creep', 'cuG', 'creep'],
 'H2': ['ceil', 'ceil', 'creep', 'ceil'], 'S2': ['cuS', 'ceil', 'cuS', 'cuG'],
 'G3': ['cuG', 'cuSb', 'cuG', 'line'], 'S3': ['cuSb', 'cuG', 'cuSb', 'line'], 'H3': ['creepB', 'creepB', 'creep', 'cuS'],
 'G4': ['cuG', 'creep', 'cuG'], 'N4': ['coach', 'creep', 'coach'], 'S4': ['cuS', 'cuG', 'creep'], 'H4': ['creep', 'creep', 'creep'],
}
ANGRY = ('', 'angry', 'angry', 'normal')
def line_at(t):
    cur = LINES[0]
    for L in LINES:
        if L['t0'] - 0.15 <= t: cur = L
    return cur
def frame(n):
    t = n/FPS; L = line_at(t); lt = max(0, t - L['t0']); key = L['key']; dur = L['t1'] - L['t0']
    spk = L['who'] if L['who'] in 'GSHN' else None
    if key == 'N0': im = card_title(lt)
    elif key == 'N2': im = card_rope(lt) if lt < dur*0.5 else sh_coach(n, 'N')
    elif key == 'N3': im = journal(lt)
    elif key == 'DUNK': im = dunk(lt)
    elif key == 'N5': im = stuck(n, lt) if lt < 3.3 else card_final(lt - 3.3)
    else:
        shots = PLAN[key]; k = min(len(shots)-1, int(lt/1.1)) if dur > 1.3 else 0
        shot = shots[k]; cfg = ANGRY if L['who'] in 'GS' else ('', 'angry', 'angry', 'smug' if key in ('H2', 'H4') else 'normal')
        if shot == 'cuG': im = sh_cu(n, 'G', spk, cfg)
        elif shot == 'cuGm': im = sh_cu(n, 'G', spk, cfg, 'muscle')
        elif shot == 'cuGt': im = sh_cu(n, 'G', spk, cfg, None, 'throw')
        elif shot == 'cuS': im = sh_cu(n, 'S', spk, cfg)
        elif shot == 'cuSb': im = sh_cu(n, 'S', spk, cfg, 'ball')
        elif shot == 'line': im = sh_line(n, spk, cfg)
        elif shot == 'creep': im = sh_creep(n, spk, cfg)
        elif shot == 'creepB':   # ball goes into the mouth at "Ням"
            p = min(1, max(0, (lt - 1.45)/0.2)); im = sh_creep(n, spk, cfg, None, p if p < 1 else None)
        elif shot == 'coach': im = sh_coach(n, spk)
        elif shot == 'rope': im = sh_rope(n, spk, lt)
        elif shot == 'ceil': im = sh_ceiling(n, spk)
        else: im = sh_wide(n, spk, cfg)
        lt2 = lt - k*1.1
        if shot.startswith(('cu', 'creep')) and lt2 < 0.2:
            z = 1 + 0.07*(1 - lt2/0.2)
            im = im.resize((int(W*z), int(H*z))).crop((int(W*(z-1)/2), int(H*(z-1)/2), int(W*(z-1)/2)+W, int(H*(z-1)/2)+H))
    caption(im, t)
    a = np.asarray(im.convert('RGB')); fo = min(1, (DUR - t)/0.5)
    return (a*fo).astype(np.uint8) if fo < 1 else a

if PREVIEW:
    D = BY['DUNK']['t0']; N5 = BY['N5']['t0']
    ts = [(L['t0']+L['t1'])/2 for L in LINES] + [D+0.4, D+1.2, D+2.0, N5+1, N5+5, BY['H3']['t0']+1.0, BY['H3']['t0']+1.7, BY['N2']['t0']+0.5]
    tiles = [Image.fromarray(frame(int(x*FPS))).resize((216, 384)) for x in ts]
    sh = Image.new('RGB', (216*10, 384*((len(tiles)+9)//10)))
    for k, tl in enumerate(tiles): sh.paste(tl, ((k % 10)*216, (k//10)*384))
    sh.save('prev.jpg'); sys.exit()
NF = int(DUR*FPS)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'mix.wav',
       '-map', '0:v', '-map', '1:a', '-t', str(DUR), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
       '-movflags', '+faststart', OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for n in range(NF): p.stdin.write(frame(n).tobytes())
p.stdin.close(); p.wait()
