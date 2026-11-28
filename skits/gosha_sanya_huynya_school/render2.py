import json, math, sys, subprocess, re
import numpy as np, librosa, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from chars import sprite, sprite_h, redmi, iphone_duo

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

# ---------- set ----------
def make_class():
    im = Image.new('RGB', (W, H), (190, 215, 190)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 180), fill=(230, 235, 225))
    d.rectangle((60, 300, 1020, 820), fill=(40, 90, 60), outline=(120, 80, 40), width=22)
    for k, s in enumerate(['2 + 2 = ?', 'ДЗ: стр. 47']):
        d.text((120, 360 + k*120), s, font=font(70), fill=(235, 240, 235))
    d.ellipse((880, 200, 980, 300), fill=(255, 255, 255), outline=(20, 18, 22), width=8)
    d.line((930, 250, 930, 215), fill=(20, 18, 22), width=6); d.line((930, 250, 960, 250), fill=(20, 18, 22), width=6)
    d.rectangle((0, 1300, W, H), fill=(170, 120, 80)); d.line((0, 1300, W, 1300), fill=(20, 18, 22), width=8)
    for y in range(1340, H, 80): d.line((0, y, W, y), fill=(150, 100, 65), width=4)
    return im
BG = make_class(); BGB = BG.filter(ImageFilter.GaussianBlur(7)); _big = BGB.resize((int(W*1.6), int(H*1.6)))
CUBG = {'G': _big.crop((0, 400, W, 400+H)), 'S': _big.crop((int(W*0.6), 400, int(W*0.6)+W, 400+H)), 'H': _big.crop((int(W*0.3), 400, int(W*0.3)+W, 400+H))}
def desk(im, y=1640):
    d = ImageDraw.Draw(im); d.rectangle((-20, y, W+20, y+90), fill=(200, 150, 100), outline=(20, 18, 22), width=8)
    d.rectangle((-20, y+90, W+20, H), fill=(150, 105, 70), outline=(20, 18, 22), width=8)

def blink(n, off, p=113): return (n+off) % p < 4

# direction: shot, G expr, S expr, H expr, H item
DIR = {
 'N1': ('wide', 'normal', 'normal', 'normal', None), 'G0': ('cuG', 'angry', 'normal', 'normal', None),
 'H0': ('cuH', 'normal', 'normal', 'normal', None), 'G1': ('cuG', 'angry', 'normal', 'normal', None),
 'S0': ('cuS', 'normal', 'angry', 'normal', None), 'H1': ('cuH', 'normal', 'angry', 'smug', 'iphone'),
 'S1': ('cuS', 'normal', 'angry', 'normal', None), 'H2': ('cuH', 'normal', 'angry', 'smug', None),
 'G2': ('cuG', 'angry', 'normal', 'normal', None), 'H3': ('wide', 'angry', 'angry', 'normal', None),
 'S2': ('cuS', 'normal', 'smug', 'normal', None), 'G3': ('cuG', 'angry', 'angry', 'smug', None),
 'S3': ('cuS', 'angry', 'angry', 'smug', None), 'H5': ('cuH', 'angry', 'angry', 'smug', 'medal'),
 'G4': ('wide', 'angry', 'angry', 'normal', None), 'S4': ('wide', 'angry', 'angry', 'normal', None),
 'H6': ('cuH', 'angry', 'angry', 'normal', None),
}
def wide(n, cfg, spk, extra=None):
    _, ge, se, he, hi = cfg; im = BG.copy(); h = 1050
    g = sprite('G', ml('G', n) if spk == 'G' else 0, int(blink(n, 0)), ge, 1, 'none', h)
    s = sprite('S', ml('S', n) if spk == 'S' else 0, int(blink(n, 50)), se, -1, 'none' if True else 'hold', h)
    hh = sprite_h(ml('H', n) if spk == 'H' else 0, int(blink(n, 20, 89)), he, 0, hi, 980)
    im.paste(g, (-90, 1760-h), g); im.paste(s, (W-s.width+90, 1760-h), s); im.paste(hh, (int(W/2-hh.width/2), 1800-980), hh)
    desk(im, 1680); return im
def closeup(n, who, cfg, spk):
    _, ge, se, he, hi = cfg; im = CUBG[who].copy(); h = 2300
    if who == 'H':
        c = sprite_h(ml('H', n), int(blink(n, 20, 89)), he, 0, hi, 2100); im.paste(c, (int(W/2-c.width/2), 120 + (int(5*math.sin(n*0.6)) if ml('H', n) else 0)), c)
    elif who == 'G':
        o = sprite_h(0, int(blink(n, 20, 89)), he, -1, None, 1900); im.paste(o, (W-300, 500), o)
        c = sprite('G', ml('G', n), int(blink(n, 0)), ge, 1, 'none', h); im.paste(c, (int(W/2-c.width/2)-80, 260 + (int(6*math.sin(n*0.5)) if ml('G', n) else 0)), c)
    else:
        o = sprite_h(0, int(blink(n, 20, 89)), he, 1, None, 1900); im.paste(o, (-o.width+300, 500), o)
        c = sprite('S', ml('S', n), int(blink(n, 50)), se, -1, 'none', h); im.paste(c, (int(W/2-c.width/2)+80, 260 + (int(6*math.sin(n*0.5)) if ml('S', n) else 0)), c)
    return im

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
    g = sprite('G', 0, 0, 'angry', 1, 'none', 1000); s = sprite('S', 0, 0, 'smug', -1, 'none', 1000); hh = sprite_h(2, 0, 'normal', 0, None, 900)
    off = int(150*max(0, 1-lt*3))
    im.paste(g, (-150-off, 900), g); im.paste(s, (W-s.width+150+off, 900), s); im.paste(hh, (int(W/2-hh.width/2), 1020+off), hh)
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
        text_c(d, s[:max(1, int(len(s)*k))], 1050, 210, (255, 230, 120), 0)
    else:
        text_c(d, '?', 1050, 230, (250, 250, 250), 0)
    hh = sprite_h(0, 0, 'smug' if answer else 'normal', -1, None, 700); im.paste(hh, (W-hh.width+60, H-700+40), hh)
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
    z = 1 + 0.12*min(1, lt/0.6); hh = sprite_h(0, 0, 'smug', 0, 'medal', int(1200*z))
    im.paste(hh, (int(W/2-hh.width/2), 380), hh)
    text_c(d, 'ОТЛИЧНИЦА ГОДА', 1560, 100); text_c(d, 'ХУЙНЯ', 1690, 120, (200, 140, 255))
    return im
def burp(n, lt):
    im = BG.copy(); d = ImageDraw.Draw(im); h = 1050
    hh = sprite_h(3, 0, 'normal', 0, None, 980); im.paste(hh, (int(W/2-hh.width/2), 1800-980), hh)
    k = min(1, lt/0.5)
    r = 200 + 900*k; cx, cy = W/2, 1300
    cloud = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cloud)
    for q in range(10):
        a = q*0.63 + lt; rr = r*0.45
        cd.ellipse((cx+r*0.6*math.cos(a)-rr, cy+r*0.4*math.sin(a)-rr, cx+r*0.6*math.cos(a)+rr, cy+r*0.4*math.sin(a)+rr), fill=(140, 200, 60, int(170*(1-0.5*k))))
    im = Image.alpha_composite(im.convert('RGBA'), cloud).convert('RGB')
    u = min(1, lt/1.5)
    for who, sgn in (('G', -1), ('S', 1)):
        sp = sprite(who, 3, 0, 'angry', -sgn, 'none', h).rotate(-sgn*720*u, expand=True)
        x = (W/2 + sgn*330) + sgn*900*u*u - sp.width/2; y = 1760 - h + (-1500*u + 500*u*u)
        im.paste(sp, (int(x), int(y)), sp)
    desk(im, 1680); d = ImageDraw.Draw(im)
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

def line_at(t):
    cur = LINES[0]
    for L in LINES:
        if L['t0'] - 0.15 <= t: cur = L
    return cur
def frame(n):
    t = n/FPS; L = line_at(t); lt = max(0, t - L['t0']); key = L['key']; dur = L['t1'] - L['t0']
    if key == 'N0': im = card_title(lt)
    elif key == 'N2': im = card_lesson(lt)
    elif key == 'N3': im = board(lt, False)
    elif key == 'H4': im = board(lt, True)
    elif key == 'N4': im = diary(lt)
    elif key == 'N5': im = card_final(lt)
    elif key == 'BURP': im = burp(n, lt)
    else:
        cfg = DIR[key]; shot = cfg[0]; spk = L['who'] if L['who'] in 'GSH' else None
        if key == 'H1' and lt < dur*0.4: cfg = ('cuH', cfg[1], cfg[2], 'normal', None)
        im = wide(n, cfg, spk) if shot == 'wide' else closeup(n, shot[2], cfg, spk)
        if (L['who'] == 'G' and cfg[1] == 'angry' or L['who'] == 'S' and cfg[2] == 'angry') and lt < 0.25:
            z = 1 + 0.06*(1 - lt/0.25)
            im = im.resize((int(W*z), int(H*z))).crop((int(W*(z-1)/2), int(H*(z-1)/2), int(W*(z-1)/2)+W, int(H*(z-1)/2)+H))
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
       '-movflags', '+faststart', 'skit_school.mp4']
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for n in range(NF): p.stdin.write(frame(n).tobytes())
p.stdin.close(); p.wait()
