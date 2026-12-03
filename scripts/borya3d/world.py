import math, numpy as np
from engine import *
R = np.random.RandomState(11)
def H(x, z):
    if abs(x) < 9 and abs(z) < 9: return 0
    return int(round(1.6*math.sin(x*0.16) + 1.3*math.cos(z*0.13) + 0.8*math.sin((x+z)*0.07)))
def build_world(E, N=40):
    blocks = {}
    for x in range(-N, N):
        for z in range(-N, N):
            h = H(x, z)
            for y in range(h-3, h+1): blocks[(x, y, z)] = 'grass' if y == h else 'dirt'
    # house
    hx0, hx1, hz0, hz1 = -9, -4, -14, -9
    for y in range(1, 5):
        for x in range(hx0, hx1+1):
            for z in range(hz0, hz1+1):
                edge = x in (hx0, hx1) or z in (hz0, hz1)
                if not edge: continue
                corner = x in (hx0, hx1) and z in (hz0, hz1)
                if corner: blocks[(x, y, z)] = 'log'
                elif z == hz1 and x == -6 and y in (1, 2): continue   # door
                elif y == 2 and ((z == hz1 and x in (-8, -5)) or (x in (hx0, hx1) and z in (-12, -11))): blocks[(x, y, z)] = 'glass'
                else: blocks[(x, y, z)] = 'planks'
    for x in range(hx0-1, hx1+2):
        for z in range(hz0-1, hz1+2): blocks[(x, 5, z)] = 'planks'
    for x in range(hx0, hx1+1):
        for z in range(hz0, hz1+1): blocks[(x, 6, z)] = 'planks' if (x in (hx0, hx1) or z in (hz0, hz1)) else blocks.get((x, 6, z), 'planks')
    # trees
    trees = [(7, -6), (11, 3), (-12, 5), (5, 12), (-6, 13), (14, -12), (-15, -3), (18, 8), (-20, 14), (22, -4), (-3, 20), (9, -16), (-18, -15), (25, 16), (0, -22)]
    for tx, tz in trees:
        gy = H(tx, tz); th = 5
        for y in range(gy+1, gy+1+th): blocks[(tx, y, tz)] = 'log'
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                for dy in range(th-1, th+2):
                    if abs(dx)+abs(dz) <= (3 if dy < th+1 else 1) and (dx or dz or dy >= th):
                        p = (tx+dx, gy+dy+1, tz+dz)
                        if p not in blocks: blocks[p] = 'leaves'
    UV = {'grass': {'top': tile_uv('grass_top'), 'bottom': tile_uv('dirt'), **{k: tile_uv('grass_side') for k in 'nsew'}},
          'dirt': {k: tile_uv('dirt') for k in ['top', 'bottom', 'n', 's', 'e', 'w']},
          'log': {'top': tile_uv('log_top'), 'bottom': tile_uv('log_top'), **{k: tile_uv('log_side') for k in 'nsew'}},
          'planks': {k: tile_uv('planks') for k in ['top', 'bottom', 'n', 's', 'e', 'w']},
          'leaves': {k: tile_uv('leaves') for k in ['top', 'bottom', 'n', 's', 'e', 'w']},
          'glass': {k: tile_uv('glass') for k in ['top', 'bottom', 'n', 's', 'e', 'w']}}
    solid = lambda b: b in ('grass', 'dirt', 'log', 'planks')
    v = []
    for (x, y, z), b in blocks.items():
        nb = {'top': (x, y+1, z), 'bottom': (x, y-1, z), 's': (x, y, z+1), 'n': (x, y, z-1), 'e': (x+1, y, z), 'w': (x-1, y, z)}
        faces = [f for f, p in nb.items() if not solid(blocks.get(p, 'air')) and not (b == 'leaves' and blocks.get(p) == 'leaves')]
        if faces: v += cube_faces(x, y, z, faces, UV[b])
    # flowers (cross quads)
    fu = tile_uv('flower')
    for _ in range(140):
        x, z = R.randint(-30, 30), R.randint(-30, 30)
        if (x, H(x, z)+1, z) in blocks: continue
        y = H(x, z)+1; c = 0.5
        v += quad((x, y, z), (x+1, y, z+1), (x+1, y+1, z+1), (x, y+1, z), fu, 0.9) + quad((x+1, y, z), (x, y, z+1), (x, y+1, z+1), (x+1, y+1, z), fu, 0.9)
    E.mesh('world', v)
    # clouds
    cu = tile_uv('cloud'); cv = []
    for _ in range(40):
        x, z, w, d = R.randint(-120, 120), R.randint(-120, 120), R.randint(6, 18), R.randint(4, 12)
        cv += cube_faces(x, 38, z, ['top', 'bottom', 'n', 's', 'e', 'w'], {k: cu for k in ['top', 'bottom', 'n', 's', 'e', 'w']}, x1=x+w, y1=40, z1=z+d)
    E.mesh('clouds', cv)
    # sun / moon quads (billboard handled by placing far away facing +z/-z)
    E.mesh('sun', quad((-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0), cu, 1.0))
    return blocks
