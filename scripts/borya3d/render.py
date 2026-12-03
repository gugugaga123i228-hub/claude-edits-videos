import sys, math, subprocess, numpy as np
sys.path.insert(0, '.')
from engine import *; from world import *
from PIL import ImageDraw, ImageFont, ImageFilter
W = H = 1080; FPS = 30; DUR = 15.6
E = Engine(W, H); build_borya(E); build_world(E)
I4 = np.eye(4, dtype='f4')
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
ENV = {'day': dict(sky_top=(0.30, 0.52, 0.95), sky_hor=(0.72, 0.84, 1.0), light=1.0),
       'gold': dict(sky_top=(0.30, 0.30, 0.62), sky_hor=(1.0, 0.62, 0.32), light=0.92, tint=(1.06, 0.84, 0.68), fogn=25, fogf=60),
       'night': dict(sky_top=(0.02, 0.02, 0.07), sky_hor=(0.05, 0.07, 0.16), light=0.2, tint=(0.75, 0.8, 1.05), eyeglow=1.0, fogn=12, fogf=45)}
def mix_env(a, b, k):
    out = {}
    for key in set(a) | set(b):
        va, vb = a.get(key, b.get(key)), b.get(key, a.get(key))
        if key == 'tint': va, vb = a.get('tint', (1, 1, 1)), b.get('tint', (1, 1, 1))
        if key == 'eyeglow': va, vb = a.get('eyeglow', 0), b.get('eyeglow', 0)
        if key in ('fogn',): va, vb = a.get('fogn', 30), b.get('fogn', 30)
        if key in ('fogf',): va, vb = a.get('fogf', 70), b.get('fogf', 70)
        out[key] = tuple(x + (y-x)*k for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb-va)*k
    return out
def ease(x): x = max(0, min(1, x)); return x*x*(3-2*x)
G = 1.0  # ground level at centre
def sun_draw(eye, d, size=1.0):
    d = np.array(d, 'f4'); d /= np.linalg.norm(d); p = np.array(eye, 'f4') + d*150
    yaw = math.atan2(-d[0], -d[2]); pitch = math.asin(d[1])
    return ('sun', T(*p) @ RY(yaw) @ RX(pitch) @ S(size))
def scene(cam, env, borya=None, sun=None):
    dr = [('world', I4), ('clouds', T(0, 0, 0))]
    if borya is not None: dr += borya_draws(**borya)
    if sun: dr.append(sun_draw(cam['eye'], sun[0], sun[1]))
    return E.frame(cam, dr, env)
CUTS = [0, 1.45, 3.02, 4.6, 7.0, 7.267, 7.567, 7.9, 8.2, 8.8, 9.4, 9.967, 10.533, 10.833, 11.967, 12.367, 12.867, 13.267, 14.77, DUR]
def shot(i, lt, n, t):
    B = lambda **k: dict(pos=k.pop('pos', (0, G, 0)), **k)
    if i == 0:   # darkness, eyes open & blink
        env = dict(sky_top=(0, 0, 0), sky_hor=(0, 0, 0), light=0.02, eyeglow=0.0 if (lt < 0.35 or 0.95 < lt < 1.08) else min(1, (lt-0.35)/0.25), fogn=50, fogf=90)
        return scene(dict(eye=(0, G+1.75, 1.1 - 0.15*lt), tgt=(0, G+1.75, 0), fov=50), env, B(head_pitch=0.05))
    if i == 1:   # sunrise + dolly back
        k = ease(lt/1.57); env = mix_env(dict(sky_top=(0, 0, 0), sky_hor=(0.02, 0.02, 0.04), light=0.03, eyeglow=1.0), ENV['gold'], k)
        r = 1.0 + 4.2*k
        return scene(dict(eye=(0.6*k, G+1.75 - 0.6*k, r), tgt=(0, G+1.6 - 0.5*k, 0), fov=50), env, B(head_yaw=0.25*math.sin(lt*2), head_pitch=0.1 - 0.15*k), sun=((0.2, 0.08, -1), 1.6))
    if i == 2:   # title: wave
        a = 0.35 + 0.25*lt
        return scene(dict(eye=(4.8*math.sin(a), G+1.3, 4.8*math.cos(a)), tgt=(0, G+1.2, 0), fov=50), ENV['gold'], B(wave=lt*9, head_yaw=0.2), sun=((0.2, 0.08, -1), 1.6))
    if i == 3:   # walking toward camera, golden
        z = -6 + lt*1.6
        return scene(dict(eye=(1.2, G+0.7, z + 3.2 + lt*0.6), tgt=(0, G+1.3, z), fov=55), ENV['gold'], B(pos=(0, G, z), walk=t*7, walkamp=0.55, sword=True, head_yaw=0.15*math.sin(t*2)), sun=((-0.3, 0.07, -1), 1.6))
    if i == 4:   # close face snap look
        hy = 0.9*(1 - ease(lt/0.12))
        return scene(dict(eye=(0.15, G+1.8, 1.25), tgt=(0, G+1.75, 0), fov=45), ENV['day'], B(head_yaw=hy))
    if i == 5:   # side running
        x = -3 + lt*9
        return scene(dict(eye=(x + 0.5, G+1.0, 4.0), tgt=(x, G+1.0, 0), fov=55), ENV['day'], B(pos=(x, G, 0), yaw=math.pi/2, walk=t*13, walkamp=0.9))
    if i == 6:   # jump low angle
        j = 1.1*math.sin(min(1, lt/0.33)*math.pi)
        return scene(dict(eye=(1.6, G+0.25, 2.4), tgt=(0, G+1.6, 0), fov=60), ENV['day'], B(jump=j, walk=1.2, walkamp=0.5, rarm_raise=0.6))
    if i == 7:   # back view toward house
        return scene(dict(eye=(-4.6, G+1.9, 0.5 - lt), tgt=(-6.5, G+1.5, -11.5), fov=55), ENV['day'], B(pos=(-5.5, G, -5.5), yaw=math.pi, head_yaw=0.3*math.sin(lt*6)))
    if i == 8:   # sword swing close
        return scene(dict(eye=(1.6, G+1.5, 1.8), tgt=(0, G+1.3, 0), fov=50), ENV['gold'], B(yaw=-0.3, swing=lt/0.45, sword=True), sun=((0.6, 0.1, -1), 1.6))
    if i == 9:   # orbit on hill
        a = 2.2 + lt*1.0
        return scene(dict(eye=(4*math.sin(a), G+2.2, 4*math.cos(a)), tgt=(0, G+1.2, 0), fov=50), ENV['gold'], B(sword=True, head_yaw=0.2), sun=((0.2, 0.08, -1), 1.6))
    if i == 10:  # looking down at camera
        return scene(dict(eye=(0.2, G+0.35, 1.4), tgt=(0, G+1.9, 0), fov=62), ENV['day'], B(head_pitch=-0.45 - 0.1*lt))
    if i == 11:  # walking through trees, tracking
        x = 4 + lt*1.5
        return scene(dict(eye=(x - 1.5, G+1.4, 0.8), tgt=(x + 1, G+1.2, -3.5), fov=55), ENV['day'], B(pos=(x, G, -3.5), yaw=math.pi/2, walk=t*7, walkamp=0.55))
    if i == 12:  # night eyes flash close
        return scene(dict(eye=(0, G+1.78, 1.05), tgt=(0, G+1.75, 0), fov=45), ENV['night'], B())
    if i == 13:  # night by house
        return scene(dict(eye=(-3.6, G+1.4, -1.4 - lt*0.6), tgt=(-5.5, G+1.4, -6.5), fov=50), ENV['night'], B(pos=(-5.5, G, -6.5), yaw=0.35, head_yaw=-0.2 + 0.25*math.sin(lt*2), head_pitch=0.08*math.sin(lt*3)))
    if i == 14:  # wave day
        return scene(dict(eye=(0.8, G+1.4, 3.0), tgt=(0, G+1.3, 0), fov=50), ENV['day'], B(wave=lt*12, yaw=0.15))
    if i == 15:  # jump + swing sunset
        j = 0.9*math.sin(min(1, lt/0.45)*math.pi)
        return scene(dict(eye=(2.6, G+0.6, 2.6), tgt=(0, G+1.5, 0), fov=55), ENV['gold'], B(jump=j, swing=lt/0.4, sword=True, yaw=0.6), sun=((-0.4, 0.06, -1), 1.6))
    if i == 16:  # head tilt close
        return scene(dict(eye=(-0.4, G+1.75, 1.3), tgt=(0, G+1.72, 0), fov=45), ENV['gold'], B(head_yaw=-0.3, head_pitch=0.1), sun=((0.2, 0.06, -1), 1.6))
    if i == 17:  # final: back view sunset, rising camera, turn head
        k = ease(lt/1.5)
        return scene(dict(eye=(0.5, G+1.4 + 1.6*k, 3.0 + 2.0*k), tgt=(0, G+1.6, -6), fov=55), ENV['gold'], B(yaw=math.pi, head_yaw=math.pi*0.0 + (1.2 if lt > 0.7 else 0)*ease((lt-0.7)/0.4)), sun=((0, 0.06, -1), 2.2))
    return Image.new('RGB', (W, H))
def text_img(im, s, y, sz, col, stroke=12, alpha=1.0, scale=1.0):
    f = ImageFont.truetype(FB, int(sz*scale)); d = ImageDraw.Draw(im); w = d.textlength(s, font=f)
    d.text(((W-w)/2, y), s, font=f, fill=col, stroke_width=int(stroke*scale), stroke_fill=(10, 8, 12))
def card(k):
    im = Image.new('RGB', (W, H)); a = np.zeros((H, W, 3), np.float32); yy = np.linspace(0, 1, H)[:, None]
    a[:] = (np.array([22, 14, 40])*(1-yy) + np.array([110, 30, 90])*yy)[:, None, :][:, 0, :][:, None, :]
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    text_img(im, 'ИИ-ЭДИТЫ', H//2-120, 120, (255, 255, 255), 0); text_img(im, '@claude.edits2', H//2+40, 50, (230, 220, 240), 0)
    return im
def frame(n):
    t = n/FPS
    i = max(k for k in range(len(CUTS)-1) if CUTS[k] <= t) if t < CUTS[-1] else len(CUTS)-2
    lt = t - CUTS[i]
    if i == 18: im = card(lt)
    else: im = shot(i, lt, n, t)
    # punch-in on every cut after intro
    if i >= 3 and i != 18 and lt < 0.14:
        z = 1 + 0.06*(1 - lt/0.14); w2 = int(W*z); im = im.resize((w2, w2), Image.BILINEAR); o = (w2-W)//2; im = im.crop((o, o, o+W, o+W))
    if i == 2:   # title
        k = ease(lt/0.22); y = -250 + (330+250)*k
        text_img(im, 'БОРЯ', y, 230, (245, 212, 40), 14)
        if lt > 0.55: text_img(im, 'мод для Майнкрафта', 640, 62, (255, 255, 255), 9, scale=min(1, 0.6 + (lt-0.55)*3))
    if i == 17 and lt > 1.15:   # cross to card
        k = min(1, (lt-1.15)/0.35); im = Image.blend(im, card(0), k)
    # crossfade intro->sunrise
    a = np.asarray(im).astype(np.float32)
    a = np.clip((a/255.0)**0.95*255*1.03, 0, 255)
    if t > DUR - 0.35: a *= max(0, (DUR - t)/0.35)
    return a.astype(np.uint8)
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        ts = [(CUTS[k]+CUTS[k+1])/2 for k in range(len(CUTS)-1)] + [0.6, 1.0, 2.0, 3.3]
        tl = [Image.fromarray(frame(int(x*FPS))).resize((216, 216)) for x in ts]
        sh = Image.new('RGB', (216*8, 216*((len(tl)+7)//8)))
        for k, x in enumerate(tl): sh.paste(x, ((k % 8)*216, (k//8)*216))
        sh.save('prev.jpg'); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'a.wav',
                          '-map', '0:v', '-map', '1:a', '-t', str(DUR), '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', 'out_raw.mp4'], stdin=subprocess.PIPE)
    for n in range(int(DUR*FPS)): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
