# procedural Minecraft-like 16x16 block textures -> atlas 256x256 (16 tiles per row). Боря skin placed at tile region (0,192) 64x64
import numpy as np
from PIL import Image
R = np.random.RandomState(7)
def noise(base, var, size=16, seed=None):
    r = np.random.RandomState(seed) if seed is not None else R
    a = np.array(base, float)[None, None, :] + r.randint(-var, var+1, (size, size, 1))
    return np.clip(a, 0, 255)
def grass_top(): return noise((95, 159, 53), 18, seed=1)
def dirt(): 
    a = noise((134, 96, 67), 16, seed=2)
    for _ in range(14):
        x, y = R.randint(0, 16, 2); a[y, x] = (100, 70, 50)
    return a
def grass_side():
    a = dirt(); g = grass_top()
    for x in range(16):
        h = 3 + R.randint(0, 3); a[:h, x] = g[:h, x]
    return a
def log_side():
    a = noise((104, 83, 51), 10, seed=3)
    for x in range(0, 16, 3): a[:, x] = a[:, x]*0.75
    return a
def log_top():
    a = noise((165, 132, 84), 8, seed=4); 
    for r in (2, 5): 
        a[r:16-r, r] = a[r:16-r, 15-r] = a[r, r:16-r] = a[15-r, r:16-r] = (120, 92, 56)
    a[0, :] = a[15, :] = a[:, 0] = a[:, 15] = (104, 83, 51); return a
def leaves():
    a = noise((60, 120, 40), 25, seed=5); al = (R.rand(16, 16) > 0.18).astype(float)*255
    return np.concatenate([a, al[..., None]], 2)
def planks():
    a = noise((162, 130, 78), 10, seed=6)
    for y in (3, 7, 11, 15): a[y, :] = (110, 86, 50)
    for y0, x in ((0, 5), (4, 12), (8, 3), (12, 9)): a[y0:y0+3, x] = (120, 94, 56)
    return a
def stone(): return noise((125, 125, 125), 14, seed=8)
def flower():
    a = np.zeros((16, 16, 4)); a[8:16, 7:9] = (60, 140, 40, 255); a[4:8, 5:11] = (220, 40, 40, 255); a[5:7, 7:9] = (250, 220, 60, 255); return a
def glass():
    a = np.zeros((16, 16, 4)); a[:] = (200, 230, 255, 40); a[0, :] = a[15, :] = a[:, 0] = a[:, 15] = (220, 240, 255, 255); a[3, 3:6] = a[4, 4:7] = (255, 255, 255, 200); return a
def cloud():
    a = np.zeros((16, 16, 4)); a[:] = (255, 255, 255, 255); return a
def birch():
    a = noise((215, 215, 205), 8, seed=12)
    for _ in range(9):
        x, y = R.randint(0, 14), R.randint(0, 16); a[y, x:x+R.randint(1, 3)] = (40, 40, 40)
    return a
def tallgrass():
    a = np.zeros((16, 16, 4))
    for x in range(1, 15, 2):
        h = R.randint(6, 15)
        for y in range(16-h, 16): a[y, x] = (80 + R.randint(0, 40), 150 + R.randint(0, 40), 50, 255)
    return a
def snow(): return noise((240, 245, 250), 6, seed=13)
def sword():
    a = np.zeros((16, 16, 4))
    for i in range(11): 
        a[1+i, 14-i] = (220, 225, 230, 255); a[2+i, 14-i] = (170, 175, 185, 255); a[1+i, 13-i] = (240, 240, 245, 255)
    for i in range(4): a[11+i, 4-i] = (110, 80, 40, 255)
    a[10, 2:7] = (60, 60, 70, 255); a[8:13, 4] = (60, 60, 70, 255); return a
TILES = {'grass_top': grass_top, 'grass_side': grass_side, 'dirt': dirt, 'log_side': log_side, 'log_top': log_top, 'leaves': leaves,
         'planks': planks, 'stone': stone, 'flower': flower, 'glass': glass, 'sword': sword, 'cloud': cloud, 'birch': birch, 'tallgrass': tallgrass, 'snow': snow}
def build():
    atlas = np.zeros((256, 256, 4), np.uint8); idx = {}
    for i, (k, f) in enumerate(TILES.items()):
        t = f(); 
        if t.shape[2] == 3: t = np.concatenate([t, np.full((16, 16, 1), 255)], 2)
        x, y = (i % 16)*16, (i//16)*16; atlas[y:y+16, x:x+16] = t.astype(np.uint8); idx[k] = (x, y)
    skin = np.asarray(Image.open('borya.png').convert('RGBA')); atlas[192:256, 0:64] = skin
    Image.fromarray(atlas).save('atlas.png'); return idx
if __name__ == '__main__': print(build())
