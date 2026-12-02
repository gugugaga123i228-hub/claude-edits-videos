import json, math, sys, subprocess, re, os
import numpy as np, librosa, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/claude/skit2')
from chars import sprite, sprite2
W, H, FPS, SR = 1080, 1920, 30, 44100
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
def font(sz): return ImageFont.truetype(FB, sz)

def build_timeline(order, splits, texts, gap=0.3, start=0.3, events=None, tail=1.2):
    """order: list of keys like 'N0','G1','EV:SLAM:1.2'; splits: {'g':[(a,b)..]}; texts: {key: text}"""
    t = start; lines = []
    cnt = {}
    for k in order:
        if k.startswith('EV:'):
            _, name, d = k.split(':'); d = float(d)
            lines.append(dict(who='EV', key=name, t0=t, t1=t+d, text='')); t += d + 0.1; continue
        who = k[0]; i = int(k[1:]); a, b = splits[who.lower()][i]
        lines.append(dict(who=who, key=k, src=who.lower()+'.wav', a=a, b=b, t0=t, t1=t+(b-a), text=texts[k])); t += (b-a) + gap
    return dict(lines=lines, dur=t + tail)

class Skit:
    def __init__(self, tl, fx_events=None):
        self.L = tl['lines']; self.DUR = tl['dur']
        src = {f: librosa.load(f, sr=SR)[0] for f in ('g.wav', 's.wav', 'h.wav', 'n.wav')}
        N = int((self.DUR+0.5)*SR); self.tracks = {k: np.zeros(N, np.float32) for k in 'GSHN'}; self.fx = np.zeros(N, np.float32); self.N = N
        for L in self.L:
            if L['who'] == 'EV': continue
            y = src[L['src']][int(L['a']*SR):int(L['b']*SR)]; i = int(L['t0']*SR)
            self.tracks[L['who']][i:i+len(y)] += y
        hop = SR//FPS
        def rms(x):
            n = len(x)//hop; return np.sqrt((x[:n*hop].reshape(n, hop)**2).mean(1))
        self.RMS = {}
        for k, v in self.tracks.items():
            r = rms(v); m = np.percentile(r[r > 1e-4], 90) if (r > 1e-4).any() else 1; self.RMS[k] = r/m
        self.CAPS = []
        for L in self.L:
            if L['who'] != 'EV': self.CAPS += self.chunks(L['text'], L['t0'], L['t1'])
    def add_fx(self, y, t, vol=1.0):
        i = int(t*SR); k = min(len(y), self.N-i)
        if k > 0: self.fx[i:i+k] += y[:k]*vol
    def mixdown(self, bed=None, bedvol=0.0):
        mix = self.tracks['G'] + self.tracks['S'] + self.tracks['H'] + self.tracks['N']*0.95 + self.fx
        if bed is not None:
            b = np.resize(bed, len(mix)); mix += b*bedvol
        mix = mix/np.max(np.abs(mix))*0.9; sf.write('mix.wav', mix, SR)
    def ml(self, who, n):
        r = self.RMS.get(who); 
        if r is None: return 0
        v = r[n] if n < len(r) else 0
        return 0 if v < 0.12 else 1 if v < 0.4 else 2 if v < 0.75 else 3
    def line_at(self, t):
        cur = self.L[0]
        for L in self.L:
            if L['t0'] - 0.15 <= t: cur = L
        return cur
    @staticmethod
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
    def caption(self, im, t):
        for a, b, s in self.CAPS:
            if a <= t < b:
                d = ImageDraw.Draw(im); f = font(84); w = d.textlength(s, font=f)
                while w > 1000: f = font(f.size-6); w = d.textlength(s, font=f)
                d.text(((W-w)/2, 240), s, font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(10, 8, 12)); return
    def render(self, frame_fn, out, preview=False, extra_ts=()):
        if preview:
            ts = [(L['t0']+L['t1'])/2 for L in self.L] + list(extra_ts)
            tiles = [Image.fromarray(self.final(frame_fn, int(x*FPS))).resize((216, 384)) for x in ts]
            sh = Image.new('RGB', (216*9, 384*((len(tiles)+8)//9)))
            for k, tl in enumerate(tiles): sh.paste(tl, ((k % 9)*216, (k//9)*384))
            sh.save('prev.jpg'); return
        NF = int(self.DUR*FPS)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'mix.wav',
               '-map', '0:v', '-map', '1:a', '-t', str(self.DUR), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
               '-movflags', '+faststart', out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for n in range(NF): p.stdin.write(self.final(frame_fn, n).tobytes())
        p.stdin.close(); p.wait()
    def final(self, frame_fn, n):
        t = n/FPS; im = frame_fn(n, t); self.caption(im, t)
        a = np.asarray(im.convert('RGB')); fo = min(1, (self.DUR - t)/0.5)
        return (a*fo).astype(np.uint8) if fo < 1 else a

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
def zoom(im, z, cx=W/2, cy=H/2):
    if z == 1: return im
    w2, h2 = int(W*z), int(H*z); im = im.resize((w2, h2))
    x0 = int(cx*z - W/2); y0 = int(cy*z - H/2); x0 = max(0, min(w2-W, x0)); y0 = max(0, min(h2-H, y0))
    return im.crop((x0, y0, x0+W, y0+H))
def bl(n, off, p=113): return int((n+off) % p < 4)
def whoosh(dur=0.6, seed=1):
    n = int(dur*SR); w = np.random.RandomState(seed).randn(n).astype(np.float32)
    w = np.convolve(w, np.ones(30)/30, 'same'); return w*np.sin(np.pi*np.arange(n)/n)**2*0.6
def thud(seed=2):
    n = int(0.5*SR); tt = np.arange(n)/SR
    return (np.sin(2*np.pi*55*tt)*np.exp(-tt*9) + 0.3*np.random.RandomState(seed).randn(n)*np.exp(-tt*25)).astype(np.float32)
