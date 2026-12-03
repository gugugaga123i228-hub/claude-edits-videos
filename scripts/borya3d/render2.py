import sys, math, subprocess, numpy as np, cv2
sys.path.insert(0, '.')
from engine2 import *; from world2 import *; from rig2 import *; import post
from PIL import Image, ImageDraw, ImageFont
W = H = 1080; FPS = 30; DUR = 15.6; G = 1.0
E = Engine(W, H); build_borya(E); build_world(E); I4 = np.eye(4, dtype='f4')
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
def env_gold(sun_el=0.22, az=0.0):
    return dict(sky_top=(0.20, 0.22, 0.50), sky_hor=(1.0, 0.58, 0.30), sundir=(math.sin(az), sun_el, -math.cos(az)), suncol=(1.35, 0.9, 0.55), amb=(0.42, 0.38, 0.50),
                sun_glow=(1.2, 0.75, 0.35), sun_size=0.07, fogn=28, fogf=110)
DAY = dict(sky_top=(0.22, 0.46, 0.92), sky_hor=(0.70, 0.83, 1.0), sundir=(0.45, 0.8, 0.35), suncol=(1.05, 1.0, 0.92), amb=(0.48, 0.52, 0.62), sun_glow=(0.5, 0.5, 0.4), sun_size=0.04, fogn=45, fogf=150)
NIGHT = dict(sky_top=(0.01, 0.015, 0.05), sky_hor=(0.04, 0.06, 0.14), sundir=(-0.4, 0.6, -0.5), suncol=(0.22, 0.28, 0.45), amb=(0.06, 0.07, 0.12), sun_glow=(0.5, 0.55, 0.7), sun_size=0.025,
             fogn=14, fogf=60, eyeglow=1.0, stars=0.9)
def lerp_env(a, b, k):
    out = {}
    for key in set(a) | set(b):
        va, vb = a.get(key, b.get(key)), b.get(key, a.get(key))
        if key in ('eyeglow', 'stars'): va, vb = a.get(key, 0.0), b.get(key, 0.0)
        out[key] = tuple(x + (y-x)*k for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb-va)*k
    return out
def ease(x): x = max(0.0, min(1.0, x)); return x*x*(3-2*x)
def R(cam, env, **po):
    po.setdefault('pos', (0, G, 0))
    rgb, z, sp = E.frame(cam, [('world', I4), ('clouds', I4)] + pose(**po), env)
    return rgb.astype(np.float32)/255, z, sp
CUTS = [0, 1.45, 3.02, 4.6, 7.0, 7.267, 7.567, 7.9, 8.2, 8.8, 9.4, 9.967, 10.533, 10.833, 11.967, 12.367, 12.867, 13.267, 14.77, DUR]
RNG = np.random.RandomState(4); FF = RNG.rand(40, 4)
def fireflies(f, t, k=1.0):
    img = (f*255).astype(np.uint8).copy()
    for i, (x, y, ph, sp) in enumerate(FF):
        X = int((x*W + 30*math.sin(t*0.7*(1+sp) + ph*6)) % W); Y = int((0.45 + 0.5*y)*H + 25*math.cos(t*0.9 + ph*5))
        a = 0.5 + 0.5*math.sin(t*3 + ph*9)
        cv2.circle(img, (X, Y), 4, (int(255*a*k), int(240*a*k), int(120*a*k)), -1)
    return img.astype(np.float32)/255
def shot(i, lt, t, n):
    fx = dict(bloom=0.45, dof=None, rays=0, warm=0.0, zb=0.0, blur=(0, 0), chroma=0, red=0, ff=0)
    if i == 0:
        env = lerp_env(NIGHT, dict(NIGHT, amb=(0.02, 0.02, 0.04), suncol=(0.05, 0.06, 0.1)), 1.0)
        env['eyeglow'] = 0.0 if (lt < 0.45 or 1.0 < lt < 1.12) else min(1, (lt-0.45)/0.2)
        z = 6.0 - 2.2*ease(lt/1.45)
        f, zb, sp = R(dict(eye=(0.15, G+0.55, z), tgt=(0, G+1.6, 0), fov=48), env, t=t, head_pitch=0.08)
        fx.update(dof=(zb, z, 0.8), bloom=0.9, ff=0.6); return f, fx
    if i == 1:
        k = ease(lt/1.57); env = lerp_env(NIGHT, env_gold(-0.05 + 0.27*k), k); env['eyeglow'] = 1 - k
        a = -0.25 + 0.9*k; r = 4.6
        f, zb, sp = R(dict(eye=(r*math.sin(a), G+1.2 + 0.4*k, r*math.cos(a)), tgt=(0, G+1.5, 0), fov=50), env, t=t, head_yaw=0.9*ease((lt-1.0)/0.4)*0.6, head_pitch=0.05)
        fx.update(rays=0.6*k, warm=0.6*k, dof=(zb, r, 0.5), sun=sp); return f, fx
    if i == 2:
        z = -lt*0.9
        f, zb, sp = R(dict(eye=(0.5, G+1.0, z + 3.6 - lt*0.5), tgt=(0, G+1.55, z), fov=50), env_gold(0.12, 0.15), t=t, pos=(0, G, z), gait=0.75, speed=5.5, yaw=0.0)
        fx.update(rays=0.8, warm=0.8, dof=(zb, 3.6, 0.9), sun=sp, zb=0.35*max(0, 1-lt/0.18)); return f, fx
    if i == 3:
        tl = lt*0.35 if lt < 0.5 else 0.175 + (lt-0.5)*1.0
        if lt > 1.55: tl = 1.225 + (lt-1.55)*0.4 if lt < 2.0 else 1.405 + (lt-2.0)
        z = -10 + tl*7.5; j = 1.0*math.sin(min(1, max(0, (tl-1.25)/0.45))*math.pi)
        f, zb, sp = R(dict(eye=(0.9, G+0.45, z + 3.0 + tl*0.4), tgt=(0, G+1.4 + 0.3*j, z), fov=58), env_gold(0.14, -0.4), t=tl*3, pos=(0, G, z), gait=2, speed=11, jump=j, sword=True, lean=0.05)
        fx.update(rays=0.6, warm=0.7, dof=(zb, 3.0, 0.6), sun=sp, zb=0.25*max(0, 1-lt/0.15)); return f, fx
    if i == 4:
        hy = 1.1*(1 - ease(lt/0.1))
        f, zb, sp = R(dict(eye=(0.1, G+1.82, 1.15), tgt=(0, G+1.78, 0), fov=42), DAY, t=t, head_yaw=hy)
        fx.update(dof=(zb, 1.1, 1.2), blur=(60*max(0, 1-lt/0.1), 0), chroma=3); return f, fx
    if i == 5:
        panels = []
        for k, a in enumerate((0.0, 0.9, -0.9)):
            f, zb, sp = R(dict(eye=(3.6*math.sin(a), G+1.5, 3.6*math.cos(a)), tgt=(0, G+1.25, 0), fov=36), env_gold(0.2, 0.3), t=t, head_yaw=-a*0.5)
            panels.append(f[:, 360:720])
        f = np.concatenate(panels, 1); f[:, 356:364] = 0.02; f[:, 716:724] = 0.02
        fx.update(warm=0.5); return f, fx
    if i == 6:
        j = 1.15*math.sin(min(1, lt/0.33)*math.pi)
        f, zb, sp = R(dict(eye=(1.4, G+0.2, 2.2), tgt=(0, G+1.9, -1), fov=62), env_gold(0.25, 0.6), t=t, jump=j, arms_up=0.4*j, gait=0.3)
        fx.update(rays=0.9, warm=0.7, sun=sp, zb=0.2*max(0, 1-lt/0.1)); return f, fx
    if i == 7:
        f, zb, sp = R(dict(eye=(0.3, G+1.3, 3.2 - lt*0.8), tgt=(0, G+1.7, -10), fov=48), env_gold(0.07, 0.0), t=t, yaw=math.pi, head_yaw=0.15*math.sin(lt*5))
        fx.update(rays=1.2, warm=1.0, sun=sp); return f, fx
    if i == 8:
        s = lt/0.5; yaw = -0.4 + 2*math.pi*ease(s)
        f, zb, sp = R(dict(eye=(2.0, G+1.4, 2.4), tgt=(0, G+1.2, 0), fov=50), env_gold(0.22, 0.8), t=t, yaw=yaw, swing=(s*1.6) % 1.0, sword=True, crouch=0.3)
        fx.update(warm=0.6, blur=(40*math.sin(min(1, s)*math.pi), 0), rays=0.4, sun=sp); return f, fx
    if i == 9:
        a = 0.5 + 3.2*ease(lt/0.6)
        f, zb, sp = R(dict(eye=(3.6*math.sin(a), G+1.9, 3.6*math.cos(a)), tgt=(0, G+1.3, 0), fov=52), DAY, t=t, sword=True, head_yaw=0.2)
        fx.update(dof=(zb, 3.6, 0.6), blur=(25*math.sin(min(1, lt/0.6)*math.pi), 0)); return f, fx
    if i == 10:
        f, zb, sp = R(dict(eye=(0.25, G+0.18, 1.3), tgt=(0, G+2.0, 0.1), fov=64), DAY, t=t, head_pitch=-0.5, crouch=0.1)
        fx.update(dof=(zb, 1.6, 0.4), sun=sp, rays=0.3); return f, fx
    if i == 11:
        x = -6 + lt*6.5
        f, zb, sp = R(dict(eye=(x - 0.8, G+1.2, 3.0), tgt=(x + 0.6, G+1.2, 0), fov=50), DAY, t=t*1.2, pos=(x, G, 0), yaw=math.pi/2, gait=2, speed=11)
        fx.update(dof=(zb, 3.0, 0.7)); return f, fx
    if i == 12:
        f, zb, sp = R(dict(eye=(0, G+1.8, 1.0), tgt=(0, G+1.76, 0), fov=40), NIGHT, t=t)
        fx.update(red=0.9, bloom=1.0, chroma=4); return f, fx
    if i == 13:
        f, zb, sp = R(dict(eye=(1.5 - lt*0.4, G+1.1, 4.2 - lt*0.9), tgt=(0, G+1.6, 0), fov=48), NIGHT, t=t, head_yaw=0.3*math.sin(lt*1.6), head_roll=0.12*math.sin(lt*2))
        fx.update(bloom=1.0, ff=1.0, dof=(zb, 3.8, 0.6)); return f, fx
    if i == 14:
        f, zb, sp = R(dict(eye=(0.6, G+1.45, 2.8), tgt=(0, G+1.4, 0), fov=50), DAY, t=t, wave=lt*13, head_roll=0.15)
        fx.update(zb=0.35*max(0, 1-lt/0.15), dof=(zb, 2.8, 0.7)); return f, fx
    if i == 15:
        tl = lt*0.5; j = 0.95*math.sin(min(1, tl/0.25)*math.pi)
        f, zb, sp = R(dict(eye=(2.4, G+0.5, 2.4), tgt=(0, G+1.6, 0), fov=55), env_gold(0.2, 0.9), t=t, jump=j, swing=tl/0.25, sword=True, yaw=0.7)
        fx.update(warm=0.7, rays=0.7, sun=sp); return f, fx
    if i == 16:
        f, zb, sp = R(dict(eye=(-0.35, G+1.78, 1.25), tgt=(0, G+1.74, 0), fov=42), env_gold(0.25, 0.4), t=t, head_roll=0.35*ease(lt/0.25), head_yaw=-0.25)
        fx.update(warm=0.6, dof=(zb, 1.25, 1.2)); return f, fx
    if i == 17:
        k = ease(lt/1.5)
        f, zb, sp = R(dict(eye=(0.6, G+1.3 + 2.4*k, 3.0 + 2.5*k), tgt=(0, G+1.6, -12), fov=52), env_gold(0.06, 0.05), t=t, yaw=math.pi, head_yaw=1.1*ease((lt-0.55)/0.4),
                      wave=(lt-0.75)*11 if lt > 0.75 else 0)
        fx.update(rays=1.1, warm=1.0, sun=sp); return f, fx
    return np.zeros((H, W, 3), np.float32), fx
def text_layer(f, s, y, sz, col, stroke=14, scale=1.0, glow=True):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ft = ImageFont.truetype(FB, int(sz*scale)); w = d.textlength(s, font=ft)
    d.text(((W-w)/2, y), s, font=ft, fill=col+(255,), stroke_width=int(stroke*scale), stroke_fill=(10, 8, 12, 255))
    a = np.asarray(im).astype(np.float32)/255; al = a[..., 3:4]
    if glow:
        g = cv2.GaussianBlur(a[..., :3]*al, (0, 0), 14)*0.8; f = np.clip(f + g, 0, 1)
    return f*(1-al) + a[..., :3]*al
def card(lt):
    yy = np.linspace(0, 1, H)[:, None, None]; f = (np.array([22, 14, 40])*(1-yy) + np.array([110, 30, 90])*yy)/255*np.ones((H, W, 3))
    f = text_layer(f.astype(np.float32), 'ИИ-ЭДИТЫ', H//2-120, 120, (255, 255, 255), 0, glow=False)
    return text_layer(f, '@claude.edits2', H//2+40, 50, (230, 220, 240), 0, glow=False)
def frame(n):
    t = n/FPS; i = max(k for k in range(len(CUTS)-1) if CUTS[k] <= t); lt = t - CUTS[i]
    if i == 18: f = card(lt)
    else:
        f, fx = shot(i, lt, t, n)
        if fx['dof'] is not None: zb, foc, st = fx['dof']; f = post.dof(f, zb, foc, st)
        if fx['rays'] and fx.get('sun'): f = post.godrays(f, fx['sun'], fx['rays'])
        if fx['ff']: f = fireflies(f, t, fx['ff'])
        f = post.bloom((np.clip(f, 0, 1)*255).astype(np.uint8), k=fx['bloom'])
        f = post.grade(f, warm=fx['warm'])
        if fx['red']: f = np.clip(f*np.array([1.0, 0.35, 0.35]) + np.array([0.25, 0.0, 0.02])*fx['red'], 0, 1)
        if fx['zb']: f = post.zoomblur(f, fx['zb'])
        if fx['blur'] != (0, 0): f = post.dirblur(f, *fx['blur'])
        if fx['chroma']: f = post.chroma(f, fx['chroma'])
        if i >= 3 and lt < 0.12: f = post.scale_center(f, 1 + 0.06*(1 - lt/0.12))
        f = post.vignette(f, 0.4)
        if i == 2:
            k = ease(lt/0.16); s = 1.8 - 0.8*k
            f = text_layer(f, 'БОРЯ', 300, 240, (245, 212, 40), 16, scale=s) if k > 0.02 else f
            if lt > 0.5: f = text_layer(f, 'мод для Майнкрафта', 610, 60, (255, 255, 255), 9, scale=min(1, 0.7 + (lt-0.5)*2.5))
        if i == 17 and lt > 1.15: k = min(1, (lt-1.15)/0.35); f = f*(1-k) + card(0)*k
    if t > DUR - 0.35: f = f*max(0, (DUR - t)/0.35)
    return (np.clip(f, 0, 1)*255).astype(np.uint8)
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        ts = [(CUTS[k]+CUTS[k+1])/2 for k in range(len(CUTS)-2)] + [0.7, 3.1, 5.0, 6.4]
        tl = [Image.fromarray(frame(int(x*FPS))).resize((240, 240)) for x in ts]
        sh = Image.new('RGB', (240*8, 240*((len(tl)+7)//8)))
        for k, x in enumerate(tl): sh.paste(x, ((k % 8)*240, (k//8)*240))
        sh.save('prev2.jpg'); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'a.wav',
                          '-map', '0:v', '-map', '1:a', '-t', str(DUR), '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', 'out2_raw.mp4'], stdin=subprocess.PIPE)
    for n in range(int(DUR*FPS)): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
