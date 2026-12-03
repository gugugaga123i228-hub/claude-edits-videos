import math, numpy as np
from engine2 import *
R = np.random.RandomState(21)
def Hf(x, z):
    r = math.hypot(x, z)
    if r < 11: return 0
    k = min(1, (r-11)/10)
    h = 1.4*math.sin(x*0.17) + 1.2*math.cos(z*0.14) + 0.8*math.sin((x-z)*0.09)
    m = max(0, r-38)*0.45*(0.6+0.4*math.sin(x*0.05+z*0.04))
    return int(round(k*h + m))
def build_world(E, N=70):
    B = {}
    for x in range(-N, N):
        for z in range(-N, N):
            h = Hf(x, z)
            top = 'snow' if h >= 12 else ('stone' if h >= 8 else 'grass')
            for y in range(h-2, h+1): B[(x, y, z)] = top if y == h else ('stone' if h >= 8 else 'dirt')
    trees = []
    for _ in range(260):
        x, z = R.randint(-55, 55), R.randint(-55, 55)
        if math.hypot(x, z) < 7 or Hf(x, z) >= 7: continue
        if math.hypot(x, z) < 13 and R.rand() < 0.6: continue
        trees.append((x, z))
    for tx, tz in trees:
        gy = Hf(tx, tz); th = 4 + R.randint(0, 3); log = 'birch' if R.rand() < 0.3 else 'log'
        for y in range(gy+1, gy+1+th): B[(tx, y, tz)] = log
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                for dy in range(th-2, th+2):
                    lim = 2 if dy < th else 1
                    if abs(dx) <= lim and abs(dz) <= lim and not (abs(dx) == 2 and abs(dz) == 2 and R.rand() < 0.6):
                        p = (tx+dx, gy+1+dy, tz+dz)
                        if p not in B: B[p] = 'leaves'
    UV = {'grass': {'top': tile_uv('grass_top'), 'bottom': tile_uv('dirt'), **{k: tile_uv('grass_side') for k in 'nsew'}}}
    for b, t in (('dirt', 'dirt'), ('stone', 'stone'), ('snow', 'snow'), ('leaves', 'leaves'), ('planks', 'planks')): UV[b] = {k: tile_uv(t) for k in ('top', 'bottom', 'n', 's', 'e', 'w')}
    UV['log'] = {'top': tile_uv('log_top'), 'bottom': tile_uv('log_top'), **{k: tile_uv('log_side') for k in 'nsew'}}
    UV['birch'] = {'top': tile_uv('log_top'), 'bottom': tile_uv('log_top'), **{k: tile_uv('birch') for k in 'nsew'}}
    solid = lambda p: B.get(p) in ('grass', 'dirt', 'stone', 'snow', 'log', 'birch', 'planks')
    occ = lambda p: B.get(p) is not None
    AOV = [0.42, 0.62, 0.82, 1.0]
    DIRS = {'top': (0, 1, 0), 'bottom': (0, -1, 0), 's': (0, 0, 1), 'n': (0, 0, -1), 'e': (1, 0, 0), 'w': (-1, 0, 0)}
    def vao(x, y, z, f, pts):
        nx, ny, nz = DIRS[f]; out = []
        for (px, py, pz) in pts:
            # neighbor offsets toward this corner within the face plane
            sx = 1 if px > x+0.5 else -1; sy = 1 if py > y+0.5 else -1; sz = 1 if pz > z+0.5 else -1
            a = [sx if nx == 0 else 0, sy if ny == 0 else 0, sz if nz == 0 else 0]
            axes = [i for i in range(3) if a[i] != 0]
            b = [x+nx, y+ny, z+nz]
            s1 = list(b); s1[axes[0]] += a[axes[0]]; s2 = list(b); s2[axes[1]] += a[axes[1]]; c = list(b); c[axes[0]] += a[axes[0]]; c[axes[1]] += a[axes[1]]
            o1, o2, oc = occ(tuple(s1)), occ(tuple(s2)), occ(tuple(c))
            out.append(AOV[0] if (o1 and o2) else AOV[3 - (o1 + o2 + oc)])
        return out
    v = []
    for (x, y, z), b in B.items():
        for f, (dx, dy, dz) in DIRS.items():
            p = (x+dx, y+dy, z+dz)
            if solid(p) or (b == 'leaves' and B.get(p) == 'leaves'): continue
            pts = face_pts(x, y, z, x+1, y+1, z+1, f)
            v += quad(pts, UV[b][f], NRM[f], vao(x, y, z, f, pts) if b != 'leaves' else (0.9, 0.9, 0.9, 0.9))
    for _ in range(1800):
        x, z = R.randint(-45, 45), R.randint(-45, 45); y = Hf(x, z)+1
        if (x, y, z) in B or Hf(x, z) >= 8 or (abs(x) < 3 and -14 < z < 6) or (abs(z) < 2 and -8 < x < 3): continue
        t = 'flower' if R.rand() < 0.12 else 'tallgrass'; uv = tile_uv(t); ox, oz = R.rand()*0.3, R.rand()*0.3
        for P in ([(x+ox, y, z+oz), (x+1-ox, y, z+1-oz), (x+1-ox, y+1, z+1-oz), (x+ox, y+1, z+oz)], [(x+1-ox, y, z+oz), (x+ox, y, z+1-oz), (x+ox, y+1, z+1-oz), (x+1-ox, y+1, z+oz)]):
            v += quad(P, uv, (0, 1, 0), (0.85, 0.85, 1, 1))
    E.mesh('world', v)
    cu = tile_uv('cloud'); cv = []
    for _ in range(70):
        x, z, w, d = R.randint(-200, 200), R.randint(-200, 200), R.randint(8, 26), R.randint(6, 16)
        cv += box(x, 44, z, x+w, 47, z+d, {k: cu for k in ('top', 'bottom', 'n', 's', 'e', 'w')})
    E.mesh('clouds', cv)
    return B
