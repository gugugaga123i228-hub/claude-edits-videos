import sys, math, json, numpy as np
sys.path.insert(0, '/home/claude/sklib')
from skitlib import *
SPL = {'g': [(0.1,3.87),(5.12,8.58),(9.98,12.28),(13.33,15.38),(16.67,19.75),(20.89,23.29)],
       's': [(0.01,3.13),(4.28,8.09),(9.01,12.92),(13.8,16.18),(17.0,19.01),(19.81,21.78)],
       'h': [(0.02,3.29),(4.99,8.24),(9.37,13.5),(14.61,17.09)],
       'n': [(0.0,5.22),(6.34,12.14),(13.35,17.16),(18.32,21.4)]}
TX = {'G0':'Саня, блять... глянь в окно. Только медленно.','G1':'Там хуйня бежит! За поездом, сука, бежит!','G2':'Саня... она обгоняет поезд!',
      'G3':'Она разговаривает, сука!','G4':'Она бежала двести километров ради курицы?!','G5':'Сука-а-а! Подождите нас!',
      'S0':'Чё там? Да нахуй мне твоё окно, я сплю!','S1':'Ну и пусть бежит, блять! Поезд быстрее! Мы-то едем!','S2':'Да ну нахуй! Главное, не паникуй! Закрой шторку, блять!',
      'S3':'Гоша, дверь! Держи дверь, блять!','S4':'Какую нахуй курочку?!','S5':'Блять, я тапки забыл!',
      'H0':'Ребята-а-а! Откройте! Я бегу-у-у!','H1':'Я вам курочку принесла! Вы на вокзале забыли!','H2':'Вкусную! Я её почти не ела... Только кости остались.',
      'H3':'Нижняя полка! Двигайтесь, мальчики!',
      'N0':'Гоша, Саня и Хуйня. Поезд Киев — Одесса. Ночь.','N1':'Скорость поезда — сто двадцать километров в час. Скорость Хуйни... неизвестна.',
      'N2':'Проводница проверила билеты. У Хуйни билет был.','N3':'Теперь за поездом бегут Гоша и Саня.'}
ORDER = 'N0 G0 S0 G1 S1 N1 G2 S2 H0 G3 S3 H1 S4 H2 G4 N2 H3 EV:SLAM:1.7 N3 G5 S5'.split()
TL = build_timeline(ORDER, SPL, TX); json.dump(TL, open('timeline.json', 'w'), ensure_ascii=False)
SK = Skit(TL); LBY = {L['key']: L for L in SK.L}
# fx: train rumble bed, knocks, slam
tt = np.arange(int(1.0*SR))/SR
rumble = (0.25*np.random.RandomState(5).randn(len(tt)).astype(np.float32))
rumble = np.convolve(rumble, np.ones(200)/200, 'same')*3
clack = np.zeros(int(0.75*SR), np.float32); c = thud(7)[:int(0.12*SR)]*0.5; clack[:len(c)] += c; clack[int(0.18*SR):int(0.18*SR)+len(c)] += c
bed = np.tile(clack, 400)[:SK.N]*0.35 + np.resize(rumble, SK.N)*0.6
L = LBY['H0']
for k in range(3): SK.add_fx(thud(11+k)*0.8, L['t0'] - 0.6 + k*0.22, 0.9)
L = LBY['SLAM']; SK.add_fx(thud(3), L['t0']+0.15, 1.2); SK.add_fx(whoosh(0.9, 4), L['t0']+0.3, 1.0)
glass = np.random.RandomState(9).randn(int(0.5*SR)).astype(np.float32)*np.exp(-np.arange(int(0.5*SR))/SR*10)
SK.add_fx(np.diff(glass, prepend=0)*2, L['t0']+0.35, 0.8)
SK.mixdown(bed, 0.12)
# ---------- sets ----------
OL = (20, 18, 22)
def night_view(w, h, off, creep=None, cscale=1.0, cx=0.5, cy=0.78):
    im = Image.new('RGB', (w, h), (12, 16, 40)); d = ImageDraw.Draw(im)
    for y in range(h):
        k = y/h; d.line((0, y, w, y), fill=(int(14+20*k), int(18+30*k), int(45+35*k)))
    d.ellipse((w*0.72, h*0.08, w*0.72+h*0.16, h*0.24), fill=(235, 235, 215))
    for i in range(-1, 6):   # far hills
        x = (i*w*0.45 - off*0.15) % (w*2.7) - w*0.4
        d.ellipse((x, h*0.55, x+w*0.7, h*0.95), fill=(28, 35, 60))
    d.rectangle((0, h*0.72, w, h), fill=(22, 26, 40))
    for i in range(14):      # poles / trees fast
        x = (i*w*0.33 - off*1.2) % (w*4.6) - w*0.3
        d.rectangle((x, h*0.35, x+w*0.025, h*0.86), fill=(8, 8, 14))
        d.line((x-w*0.1, h*0.38, x+w*0.12, h*0.38), fill=(8, 8, 14), width=max(2, int(w*0.006)))
    if creep is not None:
        sp = creep.resize((int(creep.width*cscale), int(creep.height*cscale)))
        im.paste(sp, (int(w*cx - sp.width/2), int(h*cy - sp.height*0.85)), sp)
    return im
def creep_run(n, spk, expr='normal', h=900, item=None, mouth=None):
    tilt = int(18*math.sin(n*0.9)); m = SK.ml('H', n) if spk == 'H' else (mouth or 0)
    return sprite2('C', m, bl(n, 20, 89), expr, (tilt, item), h)
def compartment(n, view_creep=None, curtains=True, broken=False):
    im = Image.new('RGB', (W, H), (205, 180, 130)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 300), fill=(170, 150, 110))
    win = night_view(700, 560, n*28, view_creep, 0.55 if view_creep else 1, 0.5, 0.95)
    if broken:
        win = Image.blend(win, Image.new('RGB', win.size, (30, 30, 50)), 0.2)
    im.paste(win, (190, 330)); d.rectangle((190, 330, 890, 890), outline=(110, 85, 50), width=22)
    d.line((540, 330, 540, 560), fill=(110, 85, 50), width=12)
    if broken:
        for a in range(9):
            ang = a*0.7; d.line((540, 610, 540+400*math.cos(ang), 610+300*math.sin(ang)), fill=(220, 230, 240), width=5)
    if curtains:
        for x0, x1 in ((110, 250), (830, 970)):
            d.polygon([(x0, 300), (x1, 300), (x1-20, 960), (x0+20, 960)], fill=(50, 80, 160), outline=OL)
    d.rectangle((150, 930, 930, 990), fill=(240, 235, 220), outline=OL, width=8)  # table
    d.rectangle((470, 840, 540, 930), fill=(200, 140, 60), outline=OL, width=6)   # tea glass
    d.rectangle((462, 870, 548, 935), outline=(150, 150, 160), width=10)
    d.rectangle((0, 1550, W, H), fill=(110, 70, 40))
    return im
def bunk(im, side):
    d = ImageDraw.Draw(im)
    if side == 'L': d.polygon([(-40, 1180), (330, 1260), (330, 1650), (-40, 1650)], fill=(60, 95, 175), outline=OL); d.rectangle((-40, 1640, 330, 1720), fill=(45, 70, 130), outline=OL, width=8)
    else: d.polygon([(W+40, 1180), (W-330, 1260), (W-330, 1650), (W+40, 1650)], fill=(60, 95, 175), outline=OL); d.rectangle((W-330, 1640, W+40, 1720), fill=(45, 70, 130), outline=OL, width=8)
CMP = compartment(0)
def wide(n, spk, s_state='lying', g_expr='normal', s_expr='normal', creep_in=False, view_creep=None):
    im = compartment(n, view_creep); bunk(im, 'L'); bunk(im, 'R')
    g = sprite('G', SK.ml('G', n) if spk == 'G' else 0, bl(n, 0), g_expr, 1, 'none', 1050); im.paste(g, (-40, 760), g)
    if s_state == 'lying':
        s = sprite('S', SK.ml('S', n) if spk == 'S' else 0, 1, s_expr, -1, 'none', 1000).rotate(90, expand=True); im.paste(s, (W-s.width+120, 1320), s)
    else:
        s = sprite('S', SK.ml('S', n) if spk == 'S' else 0, bl(n, 50), s_expr, -1, 'none', 1050); im.paste(s, (W-s.width+40, 760), s)
    return im
def cu(n, who, spk, expr):
    bg = compartment(n).filter(ImageFilter.GaussianBlur(6)); im = zoom(bg, 1.35, 540, 700)
    c = sprite(who, SK.ml(who, n) if spk == who else 0, bl(n, 0 if who == 'G' else 50), expr, 1 if who == 'G' else -1, 'none', 2500)
    bob = int(6*math.sin(n*0.5)) if spk == who and SK.ml(who, n) else 0
    im.paste(c, (int(W/2 - c.width/2), 330 + bob), c); return im
def window_full(n, spk, near=0.0, expr='normal'):
    # full-screen look out of the window, creep running; near 0..1 = size
    cr = creep_run(n, spk, expr, 1500)
    v = night_view(W, H, n*40, cr, 0.35 + 0.65*near, 0.25 + 0.5*near, 0.97)
    d = ImageDraw.Draw(v); d.rectangle((0, 0, W, H), outline=(110, 85, 50), width=60); return v
def window_face(n, spk, expr='normal', item=None, chew=False):
    v = night_view(W, H, n*40)
    tilt = int(4*math.sin(n*0.3)); m = SK.ml('H', n) if spk == 'H' else 0
    if chew: m = max(m, (n//4) % 3)
    c = sprite2('C', m, bl(n, 20, 89), expr, (tilt, None), 3600)
    v.paste(c, (int(W/2 - c.width/2), 380 + int(14*math.sin(n*0.25))), c)
    d = ImageDraw.Draw(v)
    if item == 'chicken' or item == 'bones':
        hx, hy = 760, 1250
        if item == 'chicken':
            d.ellipse((hx-120, hy-90, hx+80, hy+80), fill=(200, 120, 50), outline=OL, width=10)
        d.line((hx+40, hy+40, hx+170, hy+170), fill=(245, 240, 225), width=34)
        d.ellipse((hx+140, hy+140, hx+200, hy+200), fill=(245, 240, 225), outline=OL, width=6); d.ellipse((hx+165, hy+120, hx+220, hy+175), fill=(245, 240, 225), outline=OL, width=6)
    # window glass + frame
    gl = Image.new('RGBA', (W, H), (150, 180, 220, 28)); v = Image.alpha_composite(v.convert('RGBA'), gl).convert('RGB'); d = ImageDraw.Draw(v)
    d.rectangle((0, 0, W, H), outline=(110, 85, 50), width=70); d.line((W/2, 0, W/2, 300), fill=(110, 85, 50), width=26)
    return v
def train_ext(n, creep=0.0, spk=None, runners=False, away=0.0):
    im = Image.new('RGB', (W, H), (10, 14, 34)); d = ImageDraw.Draw(im)
    for y in range(0, 1100):
        k = y/1100; d.line((0, y, W, y), fill=(int(10+18*k), int(14+24*k), int(34+30*k)))
    d.ellipse((780, 150, 920, 290), fill=(235, 235, 215))
    off = n*36
    ty = 760; scale = 1 - 0.55*away; tx = away*700
    # carriages
    for i in range(-1, 4):
        x = (i*900 - off) % 3600 - 900
        x2 = x*scale + tx
        d.rounded_rectangle((x2, ty, x2 + 860*scale, ty + 520*scale), radius=20, fill=(40, 105, 60), outline=OL, width=10)
        for j in range(4):
            wx = x2 + (60 + j*200)*scale; d.rectangle((wx, ty + 80*scale, wx + 140*scale, ty + 240*scale), fill=(250, 215, 110), outline=OL, width=6)
        d.rectangle((x2, ty + 380*scale, x2 + 860*scale, ty + 400*scale), fill=(230, 210, 80))
        for j in (0, 1, 3, 4):
            d.ellipse((x2 + (90 + j*160)*scale, ty + 470*scale, x2 + (190 + j*160)*scale, ty + 570*scale), fill=(30, 30, 35), outline=OL, width=6)
    d.rectangle((0, ty + 560*scale, W, H), fill=(28, 30, 38))
    for i in range(12):
        x = (i*140 - off*1.0) % 1680 - 140; d.rectangle((x, ty + 590*scale, x + 80, ty + 610*scale), fill=(80, 60, 45))
    d.rectangle((0, ty + 575*scale, W, ty + 585*scale), fill=(140, 140, 150))
    if creep > 0:
        cr = creep_run(n, spk, 'normal', int(700 + 300*creep))
        x = -200 + creep*900; im.paste(cr, (int(x), int(1700 - cr.height*0.95)), cr)
    if runners:
        for who, x0, ph in (('G', 160, 0), ('S', 520, 1.3)):
            spk_m = SK.ml(who, n) if spk == who else 1
            sp = sprite(who, spk_m, 0, 'angry', 1, 'none', 760).rotate(-8 + 8*math.sin(n*0.8 + ph), expand=True)
            im.paste(sp, (x0, int(1150 - 40*abs(math.sin(n*0.4 + ph)))), sp)
    return im
def ticket(lt):
    im = rays(lt, (60, 70, 120), (35, 40, 80)); d = ImageDraw.Draw(im)
    z = 1 + 0.25*max(0, 1 - lt/0.3)
    tk = Image.new('RGBA', (820, 520), (0, 0, 0, 0)); td = ImageDraw.Draw(tk)
    td.rounded_rectangle((0, 0, 819, 519), radius=30, fill=(250, 240, 215), outline=OL, width=10)
    td.text((40, 30), 'УКРЗАЛІЗНИЦЯ', font=font(44), fill=(30, 60, 140)); td.text((40, 110), 'БИЛЕТ', font=font(90), fill=OL)
    td.text((40, 240), 'Пассажир: ХУЙНЯ', font=font(52), fill=OL); td.text((40, 320), 'Вагон 7, место 13', font=font(46), fill=OL)
    td.text((40, 395), 'НИЖНЯЯ ПОЛКА', font=font(52), fill=(200, 30, 40))
    tk = tk.resize((int(820*z), int(520*z))).rotate(-4, expand=True); im.paste(tk, (int(W/2 - tk.width/2), 640), tk)
    hh = sprite2('C', 1, 0, 'smug', (int(6*math.sin(lt*3)), None), 900); im.paste(hh, (W - hh.width + 100, H - 860), hh)
    return im
def card_title(lt):
    im = rays(lt, (30, 40, 90), (15, 20, 50)); d = ImageDraw.Draw(im)
    g = sprite('G', 0, 0, 'angry', 1, 'none', 1000); s = sprite('S', 0, 0, 'smug', -1, 'none', 1000); hh = sprite2('C', 2, 0, 'normal', (int(8*math.sin(lt*3)), None), 1150)
    off = int(150*max(0, 1-lt*3))
    im.paste(g, (-150-off, 900), g); im.paste(s, (W-s.width+150+off, 900), s); im.paste(hh, (int(W/2-hh.width/2), 780+off), hh)
    text_c(d, 'ГОША, САНЯ', 520, 110, (120, 230, 130)); text_c(d, 'И ХУЙНЯ', 650, 130, (200, 140, 255))
    text_c(d, 'ХУЙНЯ БЕЖИТ ЗА ПОЕЗДОМ', 820, 56, (255, 240, 160), 7)
    return im
def inside_h(n, spk, lt, slam=None):
    im = compartment(n, broken=slam is not None and slam > 0.25); bunk(im, 'L'); bunk(im, 'R')
    tilt = int(4*math.sin(n*0.2))
    hh = sprite2('C', SK.ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), 'smug', (tilt, None), 1300)
    if slam is None:
        im.paste(hh, (W - hh.width + 160, 520), hh)
        g = sprite('G', 0, 1, 'normal', 1, 'none', 1000); im.paste(g, (-60, 800), g)
        s = sprite('S', 0, 0, 'angry', 1, 'none', 950); im.paste(s, (150, 860), s)
    else:
        drop = min(1, slam/0.2); y = int(150 - 150*drop); im.paste(hh, (W - hh.width + 160, 520 + y + (40 if 0.2 < slam < 0.35 else 0)), hh)
        u = max(0, min(1, (slam - 0.2)/0.9))
        for who, x0, sg in (('G', -60, 1), ('S', 150, -1)):
            sp = sprite(who, 3, 0, 'normal', 1, 'none', 1000)
            sc = 1 - 0.8*u; sp = sp.resize((max(10, int(sp.width*sc)), max(10, int(sp.height*sc)))).rotate(sg*900*u, expand=True)
            x = x0 + (540 - x0 - 200)*u + sg*60*math.sin(u*3); y2 = 800 - 300*u - 200*math.sin(math.pi*u)
            if u < 0.98: im.paste(sp, (int(x), int(y2)), sp)
        d = ImageDraw.Draw(im)
        if 0.15 < slam < 1.0: text_c(d, 'ХЛОП!', 1050, 170, (255, 230, 80))
        if slam < 0.4:
            s = int(22*(1-slam/0.4)); im = im.transform(im.size, Image.AFFINE, (1, 0, s*math.sin(slam*90), 0, 1, s*math.cos(slam*70)))
    return im
PLAN = {'G0': ['cuG', 'wide'], 'S0': ['wide', 'cuS'], 'G1': ['cuG', 'win0', 'cuG'], 'S1': ['cuS', 'wideS', 'cuS'], 'G2': ['win1', 'cuG'],
        'S2': ['cuS', 'wideS', 'cuS', 'wideS'], 'G3': ['cuG', 'face'], 'S3': ['cuS', 'wideS'], 'S4': ['cuS', 'face'], 'G4': ['cuG', 'wideS', 'cuG']}
def frame(n, t):
    L = SK.line_at(t); lt = max(0, t - L['t0']); key = L['key']; dur = L['t1'] - L['t0']
    spk = L['who'] if L['who'] in 'GSHN' else None
    if key == 'N0': return card_title(lt) if lt < 2.4 else train_ext(n)
    if key == 'N1': return train_ext(n, creep=min(1, 0.15 + lt/6), spk=spk)
    if key == 'N2': return ticket(lt)
    if key == 'N3': return train_ext(n, runners=True, away=min(1, lt/3), spk=None)
    if key in ('G5', 'S5'): return train_ext(n, runners=True, away=1.0, spk=spk)
    if key == 'H0': return window_face(n, spk, 'normal')
    if key == 'H1': return window_face(n, spk, 'smug', 'chicken')
    if key == 'H2': return window_face(n, spk, 'smug', 'bones', chew=lt > dur*0.6)
    if key == 'H3': return inside_h(n, spk, lt)
    if key == 'SLAM': return inside_h(n, None, lt, slam=lt)
    shots = PLAN[key]; k = min(len(shots)-1, int(lt/1.15)) if dur > 1.3 else 0; shot = shots[k]
    lt2 = lt - k*1.15; ang = key in ('G1', 'G3', 'G4', 'S1', 'S2', 'S3', 'S4')
    ge = 'angry' if ang and key[0] == 'G' else 'normal'; se = 'angry' if key[0] == 'S' and key != 'S0' else 'normal'
    if shot == 'cuG': im = cu(n, 'G', spk, ge)
    elif shot == 'cuS': im = cu(n, 'S', spk, se)
    elif shot == 'wide': im = wide(n, spk, 'lying', 'normal', 'normal')
    elif shot == 'wideS': im = wide(n, spk, 'sit', ge, se, view_creep=creep_run(n, None, 'normal', 900))
    elif shot == 'win0': im = window_full(n, None, 0.1)
    elif shot == 'win1': im = window_full(n, None, 0.35 + lt*0.1)
    elif shot == 'face': im = window_face(n, None, 'smug')
    if shot in ('cuG', 'cuS') and lt2 < 0.2:
        im = zoom(im, 1 + 0.07*(1 - lt2/0.2))
    return im
SK.render(frame, 'skit_train.mp4', preview=len(sys.argv) > 1, extra_ts=[LBY['SLAM']['t0']+0.3, LBY['SLAM']['t0']+0.7, LBY['N3']['t0']+1.5])
