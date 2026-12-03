import numpy as np, cv2, math
def bloom(a, thr=0.72, k=0.45, sig=18):
    f = a.astype(np.float32)/255; l = f.max(2)
    m = np.clip((l-thr)/(1-thr), 0, 1)[..., None]*f
    sm = cv2.resize(m, (m.shape[1]//4, m.shape[0]//4)); b = cv2.GaussianBlur(sm, (0, 0), sig/4) + cv2.GaussianBlur(sm, (0, 0), sig/1.5)*0.6
    return np.clip(f + cv2.resize(b, (a.shape[1], a.shape[0]))*k, 0, 1)
def dof(f, z, focus, strength=1.0, sig=7):
    if strength <= 0: return f
    b = cv2.GaussianBlur(f, (0, 0), sig)
    coc = np.clip(np.abs(z-focus)/(focus*0.9+0.2)*strength, 0, 1)[..., None]
    coc = cv2.GaussianBlur(coc, (0, 0), 3)[..., None] if coc.ndim == 3 else coc
    return f*(1-coc) + b*coc
def godrays(f, sunp, k=0.5, col=(1.0, 0.75, 0.45)):
    H, W = f.shape[:2]; sx, sy = (sunp[0]*0.5+0.5)*W, (1-(sunp[1]*0.5+0.5))*H
    if not (-0.3*W < sx < 1.3*W and -0.3*H < sy < 1.3*H): return f
    small = cv2.resize(f, (W//4, H//4)); m = np.clip((small.mean(2)-0.75)/0.25, 0, 1)
    acc = np.zeros_like(m); cx, cy = sx/4, sy/4
    for i in range(14):
        s = 1 - i*0.035; M = np.float32([[s, 0, cx*(1-s)], [0, s, cy*(1-s)]])
        acc += cv2.warpAffine(m, M, (m.shape[1], m.shape[0]))*(1 - i/14)
    acc = cv2.GaussianBlur(acc/7, (0, 0), 2); r = cv2.resize(acc, (W, H))[..., None]
    return np.clip(f + r*np.array(col, np.float32)*k, 0, 1)
def grade(f, warm=0.0, contrast=0.12, sat=1.12, lift=(0.02, 0.03, 0.05), gamma=0.95):
    f = np.clip(f, 0, 1)**gamma
    f = f + (f-0.5)*contrast*(1-np.abs(f-0.5)*2)
    l = f.mean(2, keepdims=True); f = l + (f-l)*sat
    f = f + np.array(lift, np.float32)*(1-f)
    if warm: f = f*np.array([1+0.08*warm, 1+0.01*warm, 1-0.08*warm], np.float32)
    return np.clip(f, 0, 1)
_V = {}
def vignette(f, k=0.35):
    H, W = f.shape[:2]
    if (H, W) not in _V:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H/2)/(H/2))**2)
        _V[(H, W)] = (1 - k*np.clip(r-0.45, 0, 1)**1.6)[..., None].astype(np.float32)
    return f*_V[(H, W)]
def zoomblur(f, amt, cx=0.5, cy=0.5, n=10):
    if amt <= 0.003: return f
    H, W = f.shape[:2]; acc = np.zeros_like(f)
    for i in range(n):
        s = 1 + amt*i/n; M = np.float32([[s, 0, W*cx*(1-s)], [0, s, H*cy*(1-s)]]); acc += cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return acc/n
def dirblur(f, dx, dy, n=10):
    if abs(dx)+abs(dy) < 1: return f
    acc = np.zeros_like(f); H, W = f.shape[:2]
    for i in range(n):
        o = (i/(n-1)-0.5); M = np.float32([[1, 0, dx*o], [0, 1, dy*o]]); acc += cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return acc/n
def chroma(f, px):
    if px < 0.5: return f
    o = f.copy(); H, W = f.shape[:2]
    M = np.float32([[1, 0, px], [0, 1, 0]]); o[..., 0] = cv2.warpAffine(f[..., 0], M, (W, H), borderMode=cv2.BORDER_REFLECT)
    M = np.float32([[1, 0, -px], [0, 1, 0]]); o[..., 2] = cv2.warpAffine(f[..., 2], M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return o
def scale_center(f, s):
    H, W = f.shape[:2]; M = np.float32([[s, 0, W/2*(1-s)], [0, s, H/2*(1-s)]]); return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
