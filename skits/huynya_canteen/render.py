# «Гоша, Саня и Хуйня» — большая перемена в столовой (радиоактивная котлета, съеденная раздача, отрыжка-финал).
# Based on gosha_sanya_huynya_school/render3.py: a cut every ~1.1 s, close-ups, reactions.
import json, math, sys, subprocess, re
import numpy as np, librosa, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from chars import sprite, sprite2

W, H, FPS, SR = 1080, 1920, 30, 44100
TL = json.load(open('timeline.json')); LINES = TL['lines']; DUR = TL['dur']
PREVIEW = len(sys.argv) > 1 and sys.argv[1] == 'preview'
OUT = 'skit_huynya_canteen.mp4'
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
def burp(d=1.6, seed=8):
    n = int(d*SR); tt = np.arange(n)/SR; f0 = 70 + 25*np.sin(2*np.pi*3*tt)
    y = np.sin(2*np.pi*np.cumsum(f0)/SR)*(1+0.6*np.sign(np.sin(2*np.pi*np.cumsum(f0*2)/SR)))
    y = y + 0.5*np.random.RandomState(seed).randn(n)*np.exp(-tt*2)
    env = np.minimum(1, tt/0.05)*np.minimum(1, (d-tt)/0.3)
    return (0.5*y*env).astype(np.float32)
def gulp(seed=3):
    n = int(0.3*SR); tt = np.arange(n)/SR; f = 300 - 600*tt
    return (0.5*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*8)).astype(np.float32)
def splash(seed=6):
    n = int(0.9*SR); tt = np.arange(n)/SR; y = np.random.RandomState(seed).randn(n).astype(np.float32)
    y = np.convolve(y, np.ones(8)/8, 'same'); return y*np.exp(-tt*5)*0.9
add(thud(f=45, d=1.0), BY['N0']['t0'], 0.6)
add(thud(f=50), BY['N2']['t0'] - 0.1, 0.5)
for k in (0, 1, 2): add(gulp(k), BY['H1']['t0'] + 1.4 + 1.3*k, 0.9)
add(gulp(5), BY['G2']['t0'] + 0.3, 0.9)
add(crunch(), BY['H2']['t0'] + 0.05, 1.0); add(crunch(7), BY['H3']['t0'] + 0.6, 0.8); add(crunch(9), BY['H3']['t0'] + 2.4, 0.8)
B0 = BY['BURP']['t0']
add(burp(), B0, 1.0); add(whoosh(0.7), B0 + 0.3, 1.0); add(whoosh(0.7, 3), B0 + 0.55, 1.0)
add(splash(), B0 + 1.35, 1.0); add(splash(7), B0 + 1.6, 0.8); add(thud(9, 40, 1.0), B0 + 1.35, 0.7)
add(burp(0.6, 2), BY['N4']['t0'] + 8.2, 0.6)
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

# ---------- canteen set ----------
INK = (20, 18, 22)
def pot(d, cx, by, w, h, col=(190, 195, 205), soup=None):
    d.rectangle((cx-w/2, by-h, cx+w/2, by), fill=col, outline=INK, width=8)
    d.ellipse((cx-w/2, by-h-0.12*w, cx+w/2, by-h+0.12*w), fill=soup or (150, 155, 165), outline=INK, width=8)
    for k in (-1, 1): d.rectangle((cx+k*w/2-(20 if k > 0 else -20)*0 + (0 if k > 0 else -40), by-h*0.75, cx+k*w/2+(40 if k > 0 else 0), by-h*0.65), fill=col, outline=INK, width=6)
def make_canteen(full=True):
    im = Image.new('RGB', (W, H), (238, 226, 196)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 120), fill=(210, 195, 160))
    for x in range(0, W, 90):    # tiles
        for y in range(380, 1060, 90): d.rectangle((x, y, x+90, y+90), outline=(215, 205, 175), width=3)
    d.rectangle((60, 430, 1020, 610), fill=(255, 250, 235), outline=INK, width=8)   # menu board
    f = font(46); d.text((90, 445), 'МЕНЮ:', font=f, fill=(180, 40, 40))
    d.text((90, 505), 'БОРЩ · КОТЛЕТА · ПЮРЕ · КОМПОТ', font=font(40), fill=(40, 40, 60))
    # counter (раздача)
    d.rectangle((0, 840, W, 1130), fill=(170, 175, 185), outline=INK, width=8)
    d.rectangle((0, 820, W, 860), fill=(205, 210, 220), outline=INK, width=6)
    if full:
        pot(d, 180, 830, 230, 200, soup=(190, 40, 50)); pot(d, 520, 830, 200, 160, soup=(245, 225, 150)); pot(d, 860, 830, 200, 260, (200, 120, 90), soup=(200, 90, 110))
        f = font(34)
        for x, s in ((180, 'БОРЩ'), (520, 'ПЮРЕ'), (860, 'КОМПОТ')):
            tw = d.textlength(s, font=f); d.text((x-tw/2, 870), s, font=f, fill=INK)
    d.rectangle((0, 1130, W, H), fill=(120, 150, 170)); d.line((0, 1130, W, 1130), fill=INK, width=8)
    for y in (1300, 1500, 1730): d.line((0, y, W, y), fill=(105, 135, 155), width=3)
    for x in range(-200, W+200, 220): d.line((x, 1130, x - 150, H), fill=(105, 135, 155), width=3)
    f = font(56); tw = d.textlength('СТОЛОВАЯ', font=f); d.text((540-tw/2, 30), 'СТОЛОВАЯ', font=f, fill=(140, 60, 30))
    return im
CAN = make_canteen(); CANB = CAN.filter(ImageFilter.GaussianBlur(5))
CAN0 = make_canteen(False); CAN0B = CAN0.filter(ImageFilter.GaussianBlur(5))
def cutlet(im, cx, cy, r, t=0):
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    rr = r*(1.35 + 0.08*math.sin(t*9)); gd.ellipse((cx-rr*1.3, cy-rr, cx+rr*1.3, cy+rr), fill=(120, 255, 60, 150))
    g = g.filter(ImageFilter.GaussianBlur(25)); im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
    d.ellipse((cx-r*1.4, cy-r*0.55+r*0.6, cx+r*1.4, cy+r*0.55+r*0.6), fill=(250, 250, 250), outline=INK, width=6)   # plate
    d.ellipse((cx-r*1.15, cy-r*0.8, cx+r*1.15, cy+r*0.8), fill=(140, 80, 40), outline=INK, width=8)
    for k in range(5): d.ellipse((cx-r*0.7+k*r*0.3, cy-r*0.3+(k % 2)*r*0.3, cx-r*0.6+k*r*0.3, cy-r*0.2+(k % 2)*r*0.3), fill=(100, 55, 25))
def puree(im, cx, cy, r):
    d = ImageDraw.Draw(im)
    d.ellipse((cx-r*1.4, cy-r*0.45+r*0.4, cx+r*1.4, cy+r*0.45+r*0.4), fill=(250, 250, 250), outline=INK, width=6)
    d.chord((cx-r, cy-r*0.9, cx+r, cy+r*0.7), 180, 360, fill=(250, 230, 150), outline=INK, width=7)
    d.ellipse((cx-r*0.5, cy-r*0.55, cx+r*0.5, cy-r*0.1), fill=(150, 90, 40), outline=INK, width=4)
def crop_z(im, z, ox, oy): return im.resize((int(W*z), int(H*z))).crop((ox, oy, ox+W, oy+H))
ATE = lambda t: t > BY['H2']['t0'] + 0.1     # котлета съедена
ATE_P = lambda t: t > BY['H3']['t0'] + 0.3   # пюре съедено
def sh_line(n, spk, cfg):
    im = CANB.copy(); _, ge, se = cfg[:3]; h = 1600; t = n/FPS
    g = sprite('G', ml('G', n) if spk == 'G' else 0, bl(n, 0), ge, 1, 'none', h)
    s = sprite('S', ml('S', n) if spk == 'S' else 0, bl(n, 50), se, -1, 'none', h)
    im.paste(g, (-110, 330), g); im.paste(s, (W - s.width + 110, 330), s)
    if not ATE(t): cutlet(im, 300, 1500, 110, t)
    if not ATE_P(t): puree(im, 790, 1520, 100)
    return im
def sh_cu(n, who, spk, cfg, item=None, arm='none'):
    im = crop_z(CANB, 1.3, 150, 250); _, ge, se = cfg[:3]; h = 2500; t = n/FPS
    e = ge if who == 'G' else se
    c = sprite(who, ml(who, n) if spk == who else 0, bl(n, 0 if who == 'G' else 50), e, 1 if who == 'G' else -1, arm, h)
    bob = int(6*math.sin(n*0.5)) if spk == who and ml(who, n) else 0
    im.paste(c, (int(W/2 - c.width/2), 300 + bob), c)
    if item == 'cutlet' and not ATE(t): cutlet(im, W/2 + 300, 1520, 170, t)
    if item == 'puree' and not ATE_P(t): puree(im, W/2 - 300, 1540, 150)
    if item == 'empty':
        d = ImageDraw.Draw(im); x = W/2 + (300 if who == 'G' else -300)
        d.ellipse((x-210, 1500, x+210, 1640), fill=(250, 250, 250), outline=INK, width=6)
        text_c(d, 'ПУСТО', 1660, 80, (255, 90, 80), 8)
    return im
def sh_creep(n, spk, cfg, item=None, swell=0.0, food=None, fp=0.0):
    im = crop_z(CANB, 1.4, 200, 100)
    im = Image.blend(im, Image.new('RGB', (W, H), (40, 0, 10)), 0.35)
    he = cfg[3] if len(cfg) > 3 else 'normal'
    tilt = 10*math.sin(n*0.07) + (6*math.sin(n*0.9) if spk == 'H' and ml('H', n) >= 2 else 0)
    c = sprite2('C', ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), he, (int(tilt), item), 3300)
    if swell: c = c.resize((int(c.width*(1 + swell)), int(c.height*(1 + 0.1*swell))))
    im.paste(c, (int(W/2 - c.width/2), 120 + int(10*math.sin(n*0.13)) - int(150*swell)), c)
    if food is not None and fp < 1:    # еда летит в пасть
        x = W/2 + 380*(1 - fp); y = 1500 - 650*fp; r = 150*(1 - 0.6*fp)
        (cutlet if food == 'cutlet' else puree)(im, x, y, r) if food != 'pot' else pot(ImageDraw.Draw(im), x, y + r, 2.2*r, 1.6*r, (200, 120, 90), (200, 90, 110))
    return im
def sh_teacher(n, spk):
    im = CAN.copy(); t = sprite2('T', ml('N', n) if spk == 'N' else 0, bl(n, 70), 'normal', None, 1900)
    im.paste(t, (int(W/2 - t.width/2) + 80, 300), t)
    d = ImageDraw.Draw(im); d.rounded_rectangle((90, 1350, 400, 1450), radius=14, fill=(220, 40, 40), outline=INK, width=6)
    d.text((115, 1365), 'ДЕЖУРНЫЙ', font=font(44), fill=(255, 255, 255)); return im
def sh_wide(n, spk, cfg):
    im = CAN.copy()
    t = sprite2('T', ml('N', n) if spk == 'N' else 0, bl(n, 70), 'normal', None, 1050); im.paste(t, (180, 330), t)
    c = sprite2('C', ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), 'normal', (int(8*math.sin(n*0.07)), None), 1650)
    im.paste(c, (int(W*0.64 - c.width/2), 90), c)
    g = sprite('G', ml('G', n) if spk == 'G' else 0, bl(n, 0), cfg[1], 1, 'none', 900)
    s = sprite('S', ml('S', n) if spk == 'S' else 0, bl(n, 50), cfg[2], -1, 'none', 900)
    im.paste(g, (20, 1000), g); im.paste(s, (W - s.width - 20, 1000), s); return im
def sh_queues(n, spk):    # Хуйня сразу во всех трёх очередях
    im = CAN0.copy(); d = ImageDraw.Draw(im)
    for k, x in enumerate((200, 540, 880)):
        c = sprite2('C', ml('H', n) if spk == 'H' else 0, bl(n, 20 + 30*k, 89), 'normal', (int(8*math.sin(n*0.07 + k)), None), 1250)
        im.paste(c, (int(x - c.width/2), 560 + 30*(k % 2)), c)
        for j in range(3):   # тощие школьники в хвосте очереди
            yy = 1500 + j*130; d.ellipse((x-40, yy-40, x+40, yy+40), fill=(250, 210, 170), outline=INK, width=5)
    text_c(d, 'ОЧЕРЕДЬ №1   №2   №3', 1830, 60, (255, 240, 160), 7)
    return im
def sh_counter(n, spk, lt):   # раздача пустеет
    gone = int(min(3, max(0, (lt - 1.2)/1.3 + 0.0001))) if spk == 'H' else 3
    im = CAN0.copy(); d = ImageDraw.Draw(im)
    pots = [(180, 230, 200, (190, 195, 205), (190, 40, 50)), (520, 200, 160, (190, 195, 205), (245, 225, 150)), (860, 200, 260, (200, 120, 90), (200, 90, 110))]
    for k, (x, w, h, col, sp) in enumerate(pots):
        if k >= gone: pot(d, x, 830, w, h, col, sp)
    c = sprite2('C', ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), 'smug', (int(10*math.sin(n*0.1)), None), 1500)
    im.paste(c, (int(W/2 - c.width/2), 40), c)
    if spk == 'H' and lt > 4.2:   # тётя Валя в колпаке, улетает вверх
        u = min(1, (lt - 4.2)/0.9); y = 1350 - 900*u
        d = ImageDraw.Draw(im); d.ellipse((700, y, 900, y+200), fill=(250, 210, 170), outline=INK, width=6)
        d.rectangle((720, y-110, 880, y+10), fill=(255, 255, 255), outline=INK, width=6)
        d.text((640, y+220), 'ТЁТЯ ВАЛЯ', font=font(46), fill=(255, 255, 255), stroke_width=6, stroke_fill=INK)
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
    im = rays(lt, (200, 110, 40), (150, 70, 25)); d = ImageDraw.Draw(im)
    g = sprite('G', 0, 0, 'angry', 1, 'none', 1000); s = sprite('S', 0, 0, 'smug', -1, 'none', 1000); hh = sprite2('C', 2, 0, 'normal', (int(8*math.sin(lt*3)), None), 1150)
    off = int(150*max(0, 1-lt*3))
    im.paste(g, (-150-off, 900), g); im.paste(s, (W-s.width+150+off, 900), s); im.paste(hh, (int(W/2-hh.width/2), 780+off), hh)
    text_c(d, 'ГОША, САНЯ', 520, 110, (120, 230, 130)); text_c(d, 'И ХУЙНЯ', 650, 130, (200, 140, 255))
    text_c(d, 'БОЛЬШАЯ ПЕРЕМЕНА', 820, 64, (255, 240, 160), 7)
    if lt > 3.6: cutlet(im, W/2, 1700, 80, lt)
    return im
def card_mid(lt):
    im = rays(lt, (120, 20, 30), (60, 5, 15), 0.4); d = ImageDraw.Draw(im)
    c = sprite2('C', 0, int(lt*3) % 4 == 0, 'smug', (int(6*math.sin(lt*2)), None), 1300)
    im.paste(c, (int(W/2 - c.width/2), 650), c)
    text_c(d, 'ТЕМ ВРЕМЕНЕМ...', 420, 110); text_c(d, 'РАЗДАЧА', 1650, 170, (255, 240, 150)); return im
def burp_fin(n, lt):
    im = CAN0.copy()
    if lt < 1.4:
        sw = 0.6 + 0.2*math.sin(lt*30)*(lt < 0.4)
        c = sprite2('C', 3, 0, 'normal', (int(-10 + 5*math.sin(lt*40)), None), 1700)
        c = c.resize((int(c.width*(1 + sw)), int(c.height*1.05))); im.paste(c, (int(300 - c.width/2), 160), c)
    else:
        c = sprite2('C', 1, 0, 'smug', (int(6*math.sin(lt*2)), None), 1700); im.paste(c, (int(300 - c.width/2), 160), c)
    d = ImageDraw.Draw(im); px, py = 820, 1700   # огромная кастрюля борща
    pot(d, px, py, 420, 380, (190, 195, 205), (190, 40, 50)); text_c(d, 'БОРЩ', py - 200, 70, (255, 230, 120), 7) if lt < 1.3 else None
    if 0.2 < lt < 1.6:   # волна отрыжки
        r = 200 + 900*(lt - 0.2); d.arc((420 - r, 900 - r, 420 + r, 900 + r), -40, 40, fill=(160, 220, 90), width=26)
    for who, dl, sgn in (('G', 0.3, 1), ('S', 0.55, -1)):
        u = min(1, max(0, (lt - dl)/0.8)); h = 650
        if u <= 0:
            sp = sprite(who, 3, 0, 'angry', 1 if who == 'G' else -1, 'none', h); x = 560 + (0 if who == 'G' else 260); y = 1300
        elif u < 1:
            sp = sprite(who, 3, 0, 'angry', 1, 'throw', h).rotate(-sgn*720*u, expand=True)
            x = 560 + (0 if who == 'G' else 260) + (px + sgn*-70 - 560 - (0 if who == 'G' else 260))*u; y = 1300 + (py - 330 - 1300)*u - 700*math.sin(math.pi*u)
        else:   # головой в борще, ноги торчат
            sp = sprite(who, 0, 1, 'angry', 1, 'none', h).rotate(180, expand=True); sp = sp.crop((0, 0, sp.width, int(sp.height*0.5)))
            x = px - sgn*90 + 5*math.sin(lt*14 + sgn); y = py - 380 - sp.height/2 + 40
        im.paste(sp, (int(x - sp.width/2), int(y - sp.height/2)), sp)
    d = ImageDraw.Draw(im)
    if 0.1 < lt < 1.3: text_c(d, 'БУЭЭЭЭЭ!!!', 1150, 170, (160, 230, 80))
    if 1.35 < lt < 2.6: text_c(d, 'ПЛЮХ!', 1150, 190, (255, 90, 80))
    if 1.35 < lt < 1.7:
        s = int(28*(1-(lt-1.35)/0.35)); im = im.transform(im.size, Image.AFFINE, (1, 0, s*math.sin(lt*90), 0, 1, s*math.cos(lt*70)))
    return im
def stuck(n, lt):
    im = crop_z(CAN0, 1.3, 150, 570); d = ImageDraw.Draw(im); px, py = 540, 1500
    pot(d, px, py, 760, 640, (190, 195, 205), (190, 40, 50))
    for who, k in (('G', -1), ('S', 1)):
        sp = sprite(who, 0, 1, 'angry', k, 'none', 1400).rotate(180, expand=True); sp = sp.crop((0, 0, sp.width, int(sp.height*0.5)))
        im.paste(sp, (int(px + k*170 - sp.width/2), int(py - 640 - sp.height + 120 + 12*math.sin(n*0.5 + k))), sp)
    d = ImageDraw.Draw(im); text_c(d, 'БЕЗ ОБЕДА', 1700, 90, (255, 240, 160), 8)
    return im
def card_final(lt):
    im = rays(lt, (255, 200, 40), (240, 120, 20), 0.5); d = ImageDraw.Draw(im)
    z = 1 + 0.12*min(1, lt/0.6); hh = sprite2('C', 1, 0, 'smug', (int(6*math.sin(lt*2)), 'medal'), int(1350*z))
    if hh.width*1.35 < W: hh = hh.resize((int(hh.width*1.35), hh.height))   # толстая после добавки
    im.paste(hh, (int(W/2-hh.width/2), 200), hh)
    text_c(d, 'СТОЛОВАЯ ЗАКРЫТА', 1530, 96); text_c(d, 'НА РЕМОНТ', 1650, 96, (255, 255, 255)); text_c(d, 'ДОБАВКА: ХУЙНЯ', 1770, 96, (200, 140, 255))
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
 'N1': ['teacher', 'line', 'teacher', 'wide', 'teacher'], 'H0': ['queues', 'queues', 'creep', 'queues'],
 'G0': ['cuGc', 'cuS', 'cuGc', 'line', 'cuGc'], 'S0': ['cuSp', 'cuGc', 'cuSp', 'line', 'cuSp', 'cuG'],
 'G1': ['cuGc', 'cuS', 'cuGc', 'line'], 'S1': ['cuS', 'cuGc', 'cuS'],
 'H1': ['counter'], 'G2': ['cuG', 'counter', 'cuG', 'cuS', 'cuG'], 'S2': ['cuS', 'creep', 'cuS', 'cuGc'],
 'G3': ['cuGc', 'creep', 'cuGc', 'line'], 'H2': ['creepC', 'creepC', 'cuGe'],
 'S3': ['cuS', 'cuGe', 'cuS', 'cuS', 'cuSe'], 'H3': ['creepP', 'creepP', 'cuSe', 'creep', 'creep'],
 'N3': ['teacher', 'creep', 'teacher'], 'H4': ['creep', 'creep'], 'G4': ['cuG', 'creepS'], 'S4': ['cuS'],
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
    elif key == 'N2': im = card_mid(lt)
    elif key == 'BURP': im = burp_fin(n, lt)
    elif key == 'N4': im = stuck(n, lt) if lt < 3.3 else card_final(lt - 3.3)
    else:
        shots = PLAN[key]; k = min(len(shots)-1, int(lt/1.1)) if dur > 1.3 else 0
        shot = shots[k]; cfg = ANGRY if L['who'] in 'GS' else ('', 'angry', 'angry', 'smug' if key in ('H2', 'H3') else 'normal')
        if key in ('G4', 'S4', 'H4'): cfg = ('', 'normal', 'normal', 'normal')
        if shot == 'cuG': im = sh_cu(n, 'G', spk, cfg)
        elif shot == 'cuGc': im = sh_cu(n, 'G', spk, cfg, 'cutlet')
        elif shot == 'cuGe': im = sh_cu(n, 'G', spk, cfg, 'empty')
        elif shot == 'cuS': im = sh_cu(n, 'S', spk, cfg)
        elif shot == 'cuSp': im = sh_cu(n, 'S', spk, cfg, 'puree')
        elif shot == 'cuSe': im = sh_cu(n, 'S', spk, cfg, 'empty')
        elif shot == 'line': im = sh_line(n, spk, cfg)
        elif shot == 'creep': im = sh_creep(n, spk, cfg, swell=0.5 if key in ('H4',) else 0)
        elif shot == 'creepS': im = sh_creep(n, spk, cfg, swell=0.5 + 0.5*min(1, (lt - 1.1)/0.9))
        elif shot == 'creepC': im = sh_creep(n, spk, cfg, food='cutlet', fp=min(1, max(0, lt/0.25)) if lt > 0.0 else 0)
        elif shot == 'creepP': im = sh_creep(n, spk, cfg, food='puree', fp=min(1, max(0, (lt - 0.1)/0.3)))
        elif shot == 'teacher': im = sh_teacher(n, spk)
        elif shot == 'queues': im = sh_queues(n, spk)
        elif shot == 'counter': im = sh_counter(n, spk, lt)
        else: im = sh_wide(n, spk, cfg)
        lt2 = lt - k*1.1
        if shot.startswith(('cu', 'creep')) and lt2 < 0.2:
            z = 1 + 0.07*(1 - lt2/0.2)
            im = im.resize((int(W*z), int(H*z))).crop((int(W*(z-1)/2), int(H*(z-1)/2), int(W*(z-1)/2)+W, int(H*(z-1)/2)+H))
    caption(im, t)
    a = np.asarray(im.convert('RGB')); fo = min(1, (DUR - t)/0.5)
    return (a*fo).astype(np.uint8) if fo < 1 else a

if PREVIEW:
    D = BY['BURP']['t0']; N4 = BY['N4']['t0']
    ts = [(L['t0']+L['t1'])/2 for L in LINES] + [D+0.3, D+0.9, D+2.0, D+4.0, N4+1, N4+5, BY['H1']['t0']+4.8, BY['H2']['t0']+0.15, BY['G4']['t0']+1.6, BY['N1']['t0']+2.5]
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
