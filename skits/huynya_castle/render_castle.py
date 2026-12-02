import sys, math, json, numpy as np
sys.path.insert(0, '/home/claude/sklib')
from skitlib import *
SPL = {'g': [(0.02,3.09),(4.21,8.0),(8.86,12.34),(13.46,15.65),(16.74,19.5),(20.6,23.13)],
       's': [(0.01,2.87),(3.94,7.14),(8.2,11.56),(12.67,15.31),(16.28,18.2),(19.19,21.46),(22.57,24.83)],
       'h': [(0.0,3.76),(4.84,7.48),(8.77,11.24)],
       'n': [(0.0,5.0),(5.78,9.73),(10.58,12.72),(13.62,19.53)]}
TX = {'G0':'Хуйня сказала, тут выход! За той дверью!','G1':'Саня... это статуя, да? Скажи, что это статуя!','G2':'Саня, она руку убрала! Руку убрала, сука!',
      'G3':'У статуи, блять, нога затекла?!','G4':'Нам пизда! Нам полная пизда!','G5':'Ужин?! Какой нахуй ужин?!',
      'S0':'Гош, нахуя мы сюда припёрлись, блять?','S1':'Наверное, блять?! Мы три часа тут ходим!','S2':'Конечно статуя, блять! Она же каменная! Не ссы.',
      'S3':'Да тебе показалось! Может, затекла.','S4':'Ложись, блять! Лазеры!','S5':'Какая нахуй мама?!','S6':'Гош... а нас хоть посолят?',
      'H0':'Я точно помню! Тут выход... наверное.','H1':'Мама! Мамочка, привет!','H2':'Мама говорит... вы будете ужин!',
      'N0':'Гоша, Саня и Хуйня. Заброшенный замок. Полночь.','N1':'И тут они увидели её. Хуйню покрупнее.','N2':'Глаза статуи загорелись.',
      'N3':'Хуйня покрупнее оказалась мамой Хуйни. Гоша и Саня остались на ужин.'}
ORDER = 'N0 S0 G0 H0 S1 N1 G1 S2 G2 S3 G3 N2 S4 EV:LASER:1.6 G4 H1 S5 H2 G5 N3 S6'.split()
TL = build_timeline(ORDER, SPL, TX); json.dump(TL, open('timeline.json', 'w'), ensure_ascii=False)
SK = Skit(TL); LBY = {L['key']: L for L in SK.L}
# fx
def zap(d=1.4):
    n = int(d*SR); tt = np.arange(n)/SR
    return (0.5*np.sign(np.sin(2*np.pi*(900 - 500*tt/d)*tt))*np.exp(-tt*1.2) + 0.2*np.random.RandomState(4).randn(n)*np.exp(-tt*3)).astype(np.float32)
L = LBY['LASER']; SK.add_fx(zap(), L['t0'], 0.45); SK.add_fx(thud(6), L['t0']+0.4, 1.0); SK.add_fx(thud(8), L['t0']+0.9, 1.0)
for k in ('N1', 'N2'): SK.add_fx(thud(9)*1.2, LBY[k]['t0']-0.1, 1.0)
L = LBY['G2']; SK.add_fx(np.convolve(np.random.RandomState(2).randn(int(0.9*SR)).astype(np.float32), np.ones(400)/400, 'same')*6, L['t0']-0.5, 0.6)
L = LBY['G3']; SK.add_fx(thud(12)*1.0, L['t0']-0.3, 1.0)
tt = np.arange(int(4*SR))/SR; drone = (np.sin(2*np.pi*55*tt) + 0.5*np.sin(2*np.pi*82.5*tt))*0.15*(0.7 + 0.3*np.sin(2*np.pi*0.25*tt))
SK.mixdown(drone.astype(np.float32), 0.25)
OL = (20, 18, 22)
# ---------- sets ----------
def hall(n, dark=0.0):
    im = Image.new('RGB', (W, H), (18, 28, 55)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y/H; d.line((0, y, W, y), fill=(int(14+18*k), int(22+26*k), int(48+40*k)))
    for x in (60, W-180):
        d.rectangle((x, 300, x+120, 1500), fill=(35, 52, 90), outline=(10, 14, 28), width=8)
        f = 0.85 + 0.15*math.sin(n*0.7 + x)
        d.ellipse((x+30, 520, x+90, 600), fill=(int(90*f), int(160*f), int(255*f))); d.rectangle((x+50, 590, x+70, 650), fill=(60, 50, 40))
    d.rectangle((0, 1500, W, H), fill=(28, 38, 66)); 
    for i in range(0, W, 180): d.line((i, 1500, i-200, H), fill=(20, 28, 50), width=5)
    return im
HALL = hall(0)
def door(im):
    d = ImageDraw.Draw(im)
    d.rectangle((300, 620, 780, 1500), fill=(30, 45, 80), outline=(10, 14, 28), width=10); d.pieslice((300, 380, 780, 860), 180, 360, fill=(30, 45, 80), outline=(10, 14, 28), width=10)
    d.line((540, 620, 540, 1500), fill=(10, 14, 28), width=10)
    for cx in (420, 660): d.polygon([(cx, 900), (cx+60, 1000), (cx, 1100), (cx-60, 1000)], outline=(80, 120, 200), width=6)
def stone(img, eyes_on=False, glow=1.0):
    a = np.asarray(img).astype(np.float32); rgb = a[..., :3]; al = a[..., 3:]
    lum = rgb.mean(2, keepdims=True)
    st = 125 + lum*0.5; out = np.concatenate([st*0.80, st*0.86, st*1.0], 2)
    edge = (lum < 30) & (al > 128); out = np.where(edge, out*0.85, out)
    if eyes_on:
        red = ((rgb[..., 0] > 140) & (rgb[..., 1] < 110))[..., None]
        out = np.where(red, np.array([255, 40*glow, 30*glow]), out)
    else:
        red = ((rgb[..., 0] > 140) & (rgb[..., 1] < 110))[..., None]; out = np.where(red, np.array([25, 30, 45]), out)
    return Image.fromarray(np.concatenate([np.clip(out, 0, 255), al], 2).astype(np.uint8), 'RGBA')
_gc = {}
GH, GY = 1320, 330
def giant(h, eyes_on=False, mouth=0):
    k = (h, eyes_on, mouth)
    if k not in _gc:
        g = stone(sprite2('C', mouth, 0, 'normal', (0, None), h), eyes_on)
        d = ImageDraw.Draw(g); w = g.width; s = h/2000
        d.polygon([(w*0.32, h*0.06), (w*0.36, -h*0.02+h*0.02), (w*0.42, h*0.04), (w*0.5, -h*0.0+h*0.01), (w*0.58, h*0.04), (w*0.64, h*0.02), (w*0.68, h*0.06)], fill=(200, 170, 60), outline=OL)
        _gc[k] = g
    return _gc[k]
def throne_room(n, eyes=False, shake=0.0, gm=0, small=True, spk=None, duck=False, gexpr='normal', hug=0.0):
    im = HALL.copy(); d = ImageDraw.Draw(im)
    d.rectangle((150, 560, 930, 1500), fill=(26, 36, 66), outline=(10, 14, 28), width=10)   # throne back
    d.rectangle((110, 1220, 970, 1320), fill=(32, 44, 78), outline=(10, 14, 28), width=10)  # seat
    g = giant(GH, eyes, gm); sx = int(shake*12*math.sin(n*2.3))
    im.paste(g, (int(W/2 - g.width/2) + sx, GY), g)
    if small:
        hh = sprite2('C', SK.ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), 'smug', (int(5*math.sin(n*0.2)), None), 520)
        if hug > 0:
            x = int(800 - 170*min(1, hug)); im.paste(hh, (x, 1260), hh)
            if hug > 1: text_c(ImageDraw.Draw(im), '♥', 1150, 120, (255, 80, 120), 0)
        else: im.paste(hh, (790, 1280), hh)
        for who, x, lk in (('G', 120, 1), ('S', 360, 1)):
            sp = sprite(who, SK.ml(who, n) if spk == who else 0, bl(n, 0 if who == 'G' else 50), gexpr, lk, 'none', 480)
            if duck: sp = sp.rotate(90 if who == 'G' else -90, expand=True); im.paste(sp, (x, 1680), sp)
            else: im.paste(sp, (x, 1330), sp)
    return im
def hand_insert(n, lt, lifted):
    im = hall(n).filter(ImageFilter.GaussianBlur(4)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1200, W, 1420), fill=(48, 68, 115), outline=(10, 14, 28), width=10)  # armrest
    up = min(1, lt/0.8) if lifted else 0
    y = 1050 - 420*up*up
    col = (150, 165, 195)
    d.rounded_rectangle((250, y, 830, y+230), radius=60, fill=col, outline=OL, width=10)
    for i in range(4): d.rounded_rectangle((280 + i*140, y+170, 380 + i*140, y+360 - (0 if up < 0.5 else 120)), radius=40, fill=col, outline=OL, width=10)
    d.rounded_rectangle((-50, y+20, 300, y+200), radius=40, fill=col, outline=OL, width=10)
    g = sprite('G', SK.ml('G', n), 0, 'normal', 1, 'none', 900); im.paste(g, (720, 1150), g)
    return im
def lasers(n, lt):
    im = throne_room(n, True, 1.0, 3, True, None, duck=lt > 0.25, gexpr='normal'); d = ImageDraw.Draw(im)
    ex = EYES
    tx = 300 + 500*math.sin(lt*3)
    for (x, y) in ex:
        d.line((x, y, tx, 1650), fill=(255, 40, 40), width=22); d.line((x, y, tx, 1650), fill=(255, 220, 220), width=7)
    for k in range(10):
        a = k*0.6 + lt*8; d.ellipse((tx + 60*math.cos(a) - 12, 1650 + 30*math.sin(a) - 12, tx + 60*math.cos(a) + 12, 1650 + 30*math.sin(a) + 12), fill=(255, 200, 60))
    text_c(d, 'ПИУ-ПИУ!', 1000, 120, (255, 90, 90))
    if lt < 0.4: im = im.transform(im.size, Image.AFFINE, (1, 0, 15*math.sin(lt*80), 0, 1, 15*math.cos(lt*60)))
    return im
def cu(n, who, spk, expr, bg=None):
    bg = (bg or HALL).filter(ImageFilter.GaussianBlur(6)); im = zoom(bg, 1.3, 540, 900)
    c = sprite(who, SK.ml(who, n) if spk == who else 0, bl(n, 0 if who == 'G' else 50), expr, 1 if who == 'G' else -1, 'none', 2500)
    bob = int(6*math.sin(n*0.5)) if spk == who and SK.ml(who, n) else 0
    im.paste(c, (int(W/2 - c.width/2), 330 + bob), c); return im
def cuH(n, spk, expr='smug'):
    im = zoom(HALL.filter(ImageFilter.GaussianBlur(6)), 1.3, 540, 900)
    c = sprite2('C', SK.ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), expr, (int(8*math.sin(n*0.1)), None), 3300)
    im.paste(c, (int(W/2 - c.width/2), 150), c); return im
def wide3(n, spk, gexpr='normal', sexpr='angry'):
    im = HALL.copy(); door(im)
    for who, x, lk, e in (('G', 40, 1, gexpr), ('S', 340, -1, sexpr)):
        sp = sprite(who, SK.ml(who, n) if spk == who else 0, bl(n, 0 if who == 'G' else 50), e, lk, 'none', 950); im.paste(sp, (x, 900), sp)
    hh = sprite2('C', SK.ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), 'smug', (int(6*math.sin(n*0.15)), None), 1150); im.paste(hh, (W - hh.width + 60, 760), hh)
    return im
def reveal(n, lt):
    z = 1.6 - 0.6*min(1, lt/3.5)
    im = throne_room(n, False, 0, 0, small=True)
    return zoom(im, z, 540, 1500 - 900*min(1, lt/3.5))
def dinner(n, lt, spk):
    im = Image.new('RGB', (W, H), (90, 40, 30)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.line((x, 0, x, H), fill=(80, 35, 26), width=6)
    d.ellipse((90, 520, 990, 1420), fill=(245, 245, 240), outline=OL, width=12); d.ellipse((200, 630, 880, 1310), outline=(200, 200, 210), width=8)
    d.rectangle((20, 400, 60, 1500), fill=(200, 200, 210), outline=OL, width=6)
    for k in range(4): d.rectangle((0 + k*22, 300, 12 + k*22, 420), fill=(200, 200, 210))
    d.rectangle((1020, 450, 1065, 1500), fill=(200, 200, 210), outline=OL, width=6)
    for who, x in (('G', 260), ('S', 540)):
        sp = sprite(who, SK.ml(who, n) if spk == who else 0, bl(n, 0 if who == 'G' else 50), 'normal', 1 if who == 'G' else -1, 'none', 640)
        im.paste(sp, (x, 640), sp)
        d = ImageDraw.Draw(im); d.polygon([(x + 110, 830), (x + 230, 830), (x + 170, 930)], fill=(250, 250, 255), outline=OL)
    d.ellipse((380, 1150, 440, 1210), fill=(40, 150, 40), outline=OL, width=5); d.ellipse((620, 1180, 670, 1230), fill=(200, 40, 40), outline=OL, width=5)
    hh = sprite2('C', SK.ml('H', n) if spk == 'H' else 1, 0, 'smug', (0, None), 900); im.paste(hh, (-160, 1350), hh)
    mm = giant(1400, True, 2); im.paste(mm, (W - 520, 1150), mm)
    return im
def card_title(lt):
    im = rays(lt, (30, 40, 90), (15, 20, 50)); d = ImageDraw.Draw(im)
    g = sprite('G', 0, 0, 'normal', 1, 'none', 1000); s = sprite('S', 0, 0, 'angry', -1, 'none', 1000); hh = sprite2('C', 2, 0, 'normal', (int(8*math.sin(lt*3)), None), 1150)
    off = int(150*max(0, 1-lt*3))
    im.paste(g, (-150-off, 900), g); im.paste(s, (W-s.width+150+off, 900), s); im.paste(hh, (int(W/2-hh.width/2), 780+off), hh)
    text_c(d, 'ГОША, САНЯ', 520, 110, (120, 230, 130)); text_c(d, 'И ХУЙНЯ', 650, 130, (200, 140, 255))
    text_c(d, 'ХУЙНЯ ПОКРУПНЕЕ', 820, 70, (255, 240, 160), 7)
    return im
g0 = np.asarray(giant(GH, True, 0)); red = (g0[..., 0] > 230) & (g0[..., 1] < 80) & (g0[..., 3] > 200)
ys, xs = np.nonzero(red); gx0 = W/2 - g0.shape[1]/2
EYES = [(gx0 + xs[xs < np.median(xs)].mean(), GY + ys.mean()), (gx0 + xs[xs >= np.median(xs)].mean(), GY + ys.mean())]
PLAN = {'S0': ['wide', 'cuS'], 'G0': ['cuG', 'wide'], 'H0': ['cuH', 'wide'], 'S1': ['cuS', 'cuH'], 'G1': ['cuG', 'room', 'cuG'],
        'S2': ['cuS', 'room', 'cuS'], 'S3': ['cuS', 'room'], 'G4': ['cuG', 'roomE', 'cuG'], 'S5': ['cuS', 'hug2'], 'G5': ['cuG', 'room2']}
def frame(n, t):
    L = SK.line_at(t); lt = max(0, t - L['t0']); key = L['key']; dur = L['t1'] - L['t0']
    spk = L['who'] if L['who'] in 'GSHN' else None
    if key == 'N0': return card_title(lt) if lt < 2.4 else zoom(wide3(n, None), 1.0 + 0.05*lt)
    if key == 'N1': return reveal(n, lt)
    if key == 'G2': return hand_insert(n, lt, True) if lt > 0.2 else hand_insert(n, 0, False)
    if key == 'G3': return throne_room(n, False, 1.0 if lt < 1.0 else 0, 0, True, spk, gexpr='angry')
    if key == 'N2': return zoom(throne_room(n, True, 0, 0, False), 2.2 - 0.6*min(1, lt/2), 540, EYES[0][1]+20)
    if key == 'S4': return throne_room(n, True, 0, 0, True, spk, gexpr='angry') if lt < 0.6 else cu(n, 'S', spk, 'angry')
    if key == 'LASER': return lasers(n, lt)
    if key == 'H1': return throne_room(n, True, 0, 1, True, spk, hug=lt/1.2)
    if key == 'H2': return cuH(n, spk, 'smug')
    if key in ('N3', 'S6'): return dinner(n, lt, spk)
    shots = PLAN[key]; k = min(len(shots)-1, int(lt/1.15)) if dur > 1.3 else 0; shot = shots[k]; lt2 = lt - k*1.15
    ge = 'angry' if key in ('G0', 'G4', 'G5') else 'normal'; se = 'angry' if key in ('S0', 'S1', 'S5') else 'normal'
    if shot == 'cuG': im = cu(n, 'G', spk, ge)
    elif shot == 'cuS': im = cu(n, 'S', spk, se)
    elif shot == 'cuH': im = cuH(n, spk)
    elif shot == 'wide': im = wide3(n, spk, ge, se)
    elif shot == 'room': im = throne_room(n, False, 0, 0, True, spk, gexpr=ge)
    elif shot == 'roomE': im = throne_room(n, True, 0, 2, True, spk, duck=True)
    elif shot == 'hug2': im = throne_room(n, True, 0, 1, True, spk, hug=2)
    elif shot == 'room2': im = throne_room(n, True, 0, 3, True, spk, gexpr='angry', hug=2)
    if shot in ('cuG', 'cuS', 'cuH') and lt2 < 0.2: im = zoom(im, 1 + 0.07*(1 - lt2/0.2))
    return im
SK.render(frame, 'skit_castle.mp4', preview=len(sys.argv) > 1, extra_ts=[LBY['G2']['t0']+1.0, LBY['LASER']['t0']+0.5, LBY['N1']['t0']+0.4])
