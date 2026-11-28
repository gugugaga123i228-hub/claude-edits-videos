import json, math, sys, subprocess, re
import numpy as np, librosa, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from chars import sprite, redmi, iphone_duo

W, H, FPS, SR = 1080, 1920, 30, 44100
TL = json.load(open('timeline.json')); LINES = TL['lines']; DUR = TL['dur']
PREVIEW = len(sys.argv) > 1 and sys.argv[1] == 'preview'
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
def font(sz): return ImageFont.truetype(FB, sz)

# ---------- audio ----------
src = {f: librosa.load(f, sr=SR)[0] for f in ('g.wav', 's.wav', 'h.wav', 'n.wav')}
N = int((DUR+0.5)*SR); tracks = {k: np.zeros(N, np.float32) for k in 'GSHN'}; fx = np.zeros(N, np.float32)
boom = librosa.load('/home/claude/gta/boom.mp3', sr=SR)[0]
for L in LINES:
    if L['who'] == 'BURP':
        i = int(L['t0']*SR); n = int(1.0*SR); tt = np.arange(n)/SR
        noise = np.random.RandomState(2).randn(n).astype(np.float32)
        growl = np.sin(2*np.pi*np.cumsum(70 + 25*np.sin(2*np.pi*9*tt))/SR)*(0.6 + 0.4*np.abs(noise))
        fx[i:i+n] += (0.7*growl*np.minimum(1, tt/0.05)*np.exp(-tt*1.8)).astype(np.float32)
        j = int((L['t0']+0.3)*SR); m = int(0.8*SR); ww = np.random.RandomState(3).randn(m).astype(np.float32)
        fx[j:j+m] += np.convolve(ww, np.ones(25)/25, 'same')*np.sin(np.pi*np.arange(m)/m)**2*0.5
        k = min(len(boom), N-i); fx[i:i+k] += boom[:k]*0.35
        continue
    y = src[L['src']][int(L['a']*SR):int(L['b']*SR)]; i = int(L['t0']*SR)
    tracks[L['who']][i:i+len(y)] += y
    if L['key'] in ('N2', 'N4'):
        i2 = max(0, i-int(0.2*SR)); k = min(len(boom), N-i2); fx[i2:i2+k] += boom[:k]*0.3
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


from chars import sprite2
# ---------- sets ----------
def make_class(dark=False):
    im = Image.new('RGB', (W, H), (235, 220, 190)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 140), fill=(250, 245, 235))
    d.rectangle((0, 1180, W, H), fill=(190, 130, 80)); d.line((0, 1180, W, 1180), fill=(20, 18, 22), width=8)
    for x in range(-200, W+200, 160): d.line((x, 1180, x - 300, H), fill=(165, 110, 65), width=5)
    d.rectangle((60, 330, 760, 820), fill=(40, 95, 65), outline=(130, 85, 40), width=22)
    d.text((110, 370), 'Контрольная работа', font=font(46), fill=(235, 240, 230))
    d.text((110, 460), '1) 2 + 2 = ?', font=font(56), fill=(235, 240, 230)); d.text((110, 560), '2) x + 5 = 7', font=font(56), fill=(235, 240, 230))
    d.rectangle((830, 280, 1060, 820), fill=(170, 215, 240), outline=(240, 240, 240), width=18)
    d.line((945, 280, 945, 820), fill=(240, 240, 240), width=12); d.line((830, 550, 1060, 550), fill=(240, 240, 240), width=12)
    d.ellipse((380, 170, 480, 270), fill=(255, 255, 255), outline=(20, 18, 22), width=8)
    d.line((430, 220, 430, 185), fill=(20, 18, 22), width=6); d.line((430, 220, 458, 220), fill=(20, 18, 22), width=6)
    d.rectangle((0, 900, W, 1180), fill=(225, 205, 170))
    return im
CLASS = make_class(); CLASSB = CLASS.filter(ImageFilter.GaussianBlur(5))
def desk_front(im, y, x0=-20, x1=W+20):
    d = ImageDraw.Draw(im)
    d.rectangle((x0, y, x1, y+60), fill=(205, 150, 95), outline=(20, 18, 22), width=8)
    d.rectangle((x0+20, y+60, x1-20, H+20), fill=(160, 110, 70), outline=(20, 18, 22), width=8)
def bl(n, off, p=113): return int((n+off) % p < 4)

def sh_desk2(n, spk, cfg):
    im = CLASSB.copy(); _, ge, se = cfg[:3]; h = 1650
    g = sprite('G', ml('G', n) if spk == 'G' else 0, bl(n, 0), ge, 1, 'none', h)
    s = sprite('S', ml('S', n) if spk == 'S' else 0, bl(n, 50), se, -1, 'none', h)
    im.paste(g, (-120, 420), g); im.paste(s, (W - s.width + 120, 420), s)
    desk_front(im, 1330); return im
def sh_cu(n, who, spk, cfg):
    im = CLASSB.resize((int(W*1.3), int(H*1.3))).crop((150, 200, 150+W, 200+H)); _, ge, se = cfg[:3]; h = 2500
    e = ge if who == 'G' else se
    c = sprite(who, ml(who, n) if spk == who else 0, bl(n, 0 if who == 'G' else 50), e, 1 if who == 'G' else -1, 'none', h)
    bob = int(6*math.sin(n*0.5)) if spk == who and ml(who, n) else 0
    im.paste(c, (int(W/2 - c.width/2), 300 + bob), c); desk_front(im, 1560); return im
def sh_creep(n, spk, cfg, item=None, low=True):
    im = CLASSB.resize((int(W*1.4), int(H*1.4))).crop((200, 100, 200+W, 100+H))
    dark = Image.new('RGB', (W, H), (40, 0, 10)); im = Image.blend(im, dark, 0.35)
    he = cfg[3] if len(cfg) > 3 else 'normal'
    tilt = 10*math.sin(n*0.07) + (6*math.sin(n*0.9) if spk == 'H' and ml('H', n) >= 2 else 0)
    c = sprite2('C', ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), he, (int(tilt), item), 3300)
    im.paste(c, (int(W/2 - c.width/2), 120 + int(10*math.sin(n*0.13))), c)
    return im
def sh_teacher(n, spk):
    im = CLASS.copy(); t = sprite2('T', ml('N', n) if spk == 'N' else 0, bl(n, 70), 'normal', None, 1900)
    im.paste(t, (int(W/2 - t.width/2) + 120, 420), t); desk_front(im, 1600, 200, W - 60); return im
def sh_wide(n, spk, cfg, creep_x=0.5):
    im = CLASS.copy()
    t = sprite2('T', ml('N', n) if spk == 'N' else 0, bl(n, 70), 'normal', None, 1000); im.paste(t, (20, 700), t)
    tilt = 8*math.sin(n*0.07)
    c = sprite2('C', ml('H', n) if spk == 'H' else 0, bl(n, 20, 89), 'normal', (int(tilt), None), 1500)
    im.paste(c, (int(W*creep_x - c.width/2), 200), c)
    g = sprite('G', ml('G', n) if spk == 'G' else 0, bl(n, 0), 'angry', 1, 'none', 1000); s = sprite('S', ml('S', n) if spk == 'S' else 0, bl(n, 50), 'normal', -1, 'none', 1000)
    im.paste(g, (40, 1150), g); im.paste(s, (W - s.width - 40, 1150), s); desk_front(im, 1580); return im
def exterior(lt):
    im = Image.new('RGB', (W, H), (140, 190, 240)); d = ImageDraw.Draw(im)
    d.rectangle((80, 520, 1000, 1500), fill=(185, 75, 55), outline=(20, 18, 22), width=10)
    for y in range(540, 1500, 40):
        for x in range(80 + (y//40 % 2)*40, 1000, 80): d.rectangle((x, y, x+76, y+36), outline=(150, 55, 40), width=3)
    for r in range(3):
        for c in range(4): d.rectangle((150 + c*215, 640 + r*260, 280 + c*215, 820 + r*260), fill=(200, 230, 250), outline=(240, 240, 240), width=10)
    d.rectangle((380, 520 - 90, 700, 520 - 10), fill=(40, 70, 150), outline=(240, 240, 240), width=6)
    f = font(56); w = d.textlength('ШКОЛА №47', font=f); d.text((540 - w/2, 445), 'ШКОЛА №47', font=f, fill=(255, 255, 255))
    d.rectangle((0, 1500, W, H), fill=(110, 170, 80)); return im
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
    im = rays(lt, (70, 30, 100), (35, 15, 55)); d = ImageDraw.Draw(im)
    g = sprite('G', 0, 0, 'angry', 1, 'none', 1000); s = sprite('S', 0, 0, 'smug', -1, 'none', 1000); hh = sprite2('C', 2, 0, 'normal', (int(8*math.sin(lt*3)), None), 1150)
    off = int(150*max(0, 1-lt*3))
    im.paste(g, (-150-off, 900), g); im.paste(s, (W-s.width+150+off, 900), s); im.paste(hh, (int(W/2-hh.width/2), 780+off), hh)
    text_c(d, 'ГОША, САНЯ', 520, 110, (120, 230, 130)); text_c(d, 'И ХУЙНЯ', 650, 130, (200, 140, 255))
    text_c(d, 'ХУЙНЯ — ТВОЙ ОДНОКЛАССНИК', 820, 52, (255, 240, 160), 7)
    return im
def board(lt, answer):
    im = Image.new('RGB', (W, H), (35, 80, 55)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, H), outline=(120, 80, 40), width=40)
    text_c(d, 'УРОК МАТЕМАТИКИ', 420, 80, (235, 240, 235), 0)
    text_c(d, '2 + 2 =', 760, 200, (250, 250, 250), 0)
    if answer:
        k = min(1, lt/0.4); s = 'ХУЙНЯ'
        text_c(d, s[:max(1, int(len(s)*k))], 1050, 210, (230, 40, 40), 0)
    else:
        text_c(d, '?', 1050, 230, (250, 250, 250), 0)
    hh = sprite2('C', 0, 0, 'smug' if answer else 'normal', (0, None), 900); im.paste(hh, (W-hh.width+180, H-900+60), hh)
    return im
def diary(lt):
    im = Image.new('RGB', (W, H), (60, 70, 140)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((120, 420, 960, 1560), radius=30, fill=(245, 245, 235), outline=(15, 12, 18), width=10)
    for y in range(520, 1520, 70): d.line((160, y, 920, y), fill=(170, 190, 230), width=4)
    d.text((170, 450), 'ДНЕВНИК: ХУЙНЯ', font=font(54), fill=(20, 20, 60))
    z = 1 + 0.6*max(0, 1 - lt/0.25)
    f = font(int(420*z)); w = d.textlength('5', font=f); d.text(((W-w)/2, 760 - 120*(z-1)), '5', font=f, fill=(220, 30, 40))
    d.text((520, 1380), 'Молодец!', font=font(60), fill=(220, 30, 40))
    return im
def card_lesson(lt):
    im = rays(lt, (40, 110, 70), (25, 75, 45), 0.4); d = ImageDraw.Draw(im)
    text_c(d, 'УРОК', 760, 170, (255, 255, 255)); text_c(d, 'МАТЕМАТИКИ', 960, 140, (255, 240, 150)); return im
def card_final(lt):
    im = rays(lt, (255, 200, 40), (240, 120, 20), 0.5); d = ImageDraw.Draw(im)
    z = 1 + 0.12*min(1, lt/0.6); hh = sprite2('C', 1, 0, 'smug', (int(6*math.sin(lt*2)), 'medal'), int(1350*z))
    im.paste(hh, (int(W/2-hh.width/2), 200), hh)
    text_c(d, 'ОТЛИЧНИЦА ГОДА', 1560, 100); text_c(d, 'ХУЙНЯ', 1690, 120, (200, 140, 255))
    return im
def burp(n, lt):
    im = CLASS.copy(); d = ImageDraw.Draw(im); h = 1050
    hh = sprite2('C', 3, 0, 'normal', (0, None), 1500); im.paste(hh, (int(W/2-hh.width/2), 200), hh)
    k = min(1, lt/0.5)
    r = 200 + 900*k; cx, cy = W/2, 1300
    cloud = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cloud)
    for q in range(10):
        a = q*0.63 + lt; rr = r*0.45
        cd.ellipse((cx+r*0.6*math.cos(a)-rr, cy+r*0.4*math.sin(a)-rr, cx+r*0.6*math.cos(a)+rr, cy+r*0.4*math.sin(a)+rr), fill=(110, 170, 40, int(190*(1-0.5*k))))
    im = Image.alpha_composite(im.convert('RGBA'), cloud).convert('RGB')
    u = min(1, lt/1.5)
    for who, sgn in (('G', -1), ('S', 1)):
        sp = sprite(who, 3, 0, 'angry', -sgn, 'none', h).rotate(-sgn*720*u, expand=True)
        x = (W/2 + sgn*330) + sgn*900*u*u - sp.width/2; y = 1760 - h + (-1500*u + 500*u*u)
        im.paste(sp, (int(x), int(y)), sp)
    desk_front(im, 1580); d = ImageDraw.Draw(im)
    if lt < 1.2: text_c(d, 'БУУУРП!', 1000, 150, (140, 220, 60))
    if lt < 0.35:
        s = int(25*(1-lt/0.35)); im = im.transform(im.size, Image.AFFINE, (1, 0, s*math.sin(lt*90), 0, 1, s*math.cos(lt*70)))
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
    if L['who'] != 'BURP': CAPS += chunks(L['text'], L['t0'], L['t1'])
def caption(im, t):
    for a, b, s in CAPS:
        if a <= t < b:
            d = ImageDraw.Draw(im); f = font(84); w = d.textlength(s, font=f)
            while w > 1000: f = font(f.size-6); w = d.textlength(s, font=f)
            d.text(((W-w)/2, 230), s, font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(10, 8, 12)); return


# ---------- shot plan: (shots cycled every ~1.1 s) ----------
PLAN = {
 'N1': ['teacher', 'wideC'], 'G0': ['cuG', 'creep', 'cuG'], 'H0': ['creep', 'desk2', 'creep'], 'G1': ['cuG', 'desk2'],
 'S0': ['cuS', 'creep', 'cuS', 'desk2'], 'H1': ['creep', 'cuS', 'creepI'], 'S1': ['cuS', 'creepI', 'cuS'], 'H2': ['creep', 'cuG'],
 'G2': ['cuG', 'creep'], 'H3': ['creep'], 'S2': ['cuS', 'desk2'], 'G3': ['cuG', 'desk2'], 'S3': ['cuS', 'teacher', 'cuS'],
 'H5': ['creepM', 'desk2', 'creepM'], 'G4': ['desk2'], 'S4': ['desk2'], 'H6': ['creep', 'creep'],
}
CFG = {'G': ('', 'angry', 'angry', 'normal'), 'S': ('', 'angry', 'angry', 'normal'), 'H': ('', 'normal', 'normal', 'normal')}
def line_at(t):
    cur = LINES[0]
    for L in LINES:
        if L['t0'] - 0.15 <= t: cur = L
    return cur
def frame(n):
    t = n/FPS; L = line_at(t); lt = max(0, t - L['t0']); key = L['key']; dur = L['t1'] - L['t0']
    spk = L['who'] if L['who'] in 'GSHN' else None
    if key == 'N0': im = exterior(lt)
    elif key == 'N2': im = card_lesson(lt)
    elif key == 'N3': im = board(lt, False) if lt > dur*0.5 else sh_teacher(n, 'N')
    elif key == 'H4': im = board(lt, True)
    elif key == 'N4': im = diary(lt) if lt > dur*0.45 else sh_teacher(n, 'N')
    elif key == 'N5': im = card_final(lt)
    elif key == 'BURP': im = burp(n, lt)
    else:
        shots = PLAN[key]; k = min(len(shots)-1, int(lt/1.1)) if dur > 1.3 else 0
        shot = shots[k]; cfg = CFG.get(L['who'], CFG['G'])
        if key in ('G2', 'G3', 'S1', 'S3'): cfg = ('', 'angry', 'angry', 'normal')
        if key in ('H2', 'H3', 'H5'): cfg = ('', 'angry', 'angry', 'smug')
        if shot == 'cuG': im = sh_cu(n, 'G', spk, cfg)
        elif shot == 'cuS': im = sh_cu(n, 'S', spk, cfg)
        elif shot == 'desk2': im = sh_desk2(n, spk, cfg)
        elif shot == 'creep': im = sh_creep(n, spk, cfg)
        elif shot == 'creepI': im = sh_creep(n, spk, cfg, 'iphone')
        elif shot == 'creepM': im = sh_creep(n, spk, cfg, 'medal')
        elif shot == 'teacher': im = sh_teacher(n, spk)
        else: im = sh_wide(n, spk, cfg)
        lt2 = lt - k*1.1
        if shot in ('cuG', 'cuS', 'creep', 'creepI', 'creepM') and lt2 < 0.2:
            z = 1 + 0.07*(1 - lt2/0.2)
            im = im.resize((int(W*z), int(H*z))).crop((int(W*(z-1)/2), int(H*(z-1)/2), int(W*(z-1)/2)+W, int(H*(z-1)/2)+H))
    if key == 'N1' and lt > 1.4:   # creep walks in
        pass
    caption(im, t)
    a = np.asarray(im.convert('RGB')); fo = min(1, (DUR - t)/0.5)
    return (a*fo).astype(np.uint8) if fo < 1 else a
if PREVIEW:
    ts = [(L['t0']+L['t1'])/2 for L in LINES] + [LINES[-2]['t0']+0.3, LINES[-2]['t0']+0.8]
    tiles = [Image.fromarray(frame(int(x*FPS))).resize((216, 384)) for x in ts]
    sh = Image.new('RGB', (216*9, 384*((len(tiles)+8)//9)))
    for k, tl in enumerate(tiles): sh.paste(tl, ((k % 9)*216, (k//9)*384))
    sh.save('prev.jpg'); sys.exit()
NF = int(DUR*FPS)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'mix.wav',
       '-map', '0:v', '-map', '1:a', '-t', str(DUR), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
       '-movflags', '+faststart', 'skit_school_v2.mp4']
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for n in range(NF): p.stdin.write(frame(n).tobytes())
p.stdin.close(); p.wait()
