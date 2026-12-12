# Original cartoon characters for the "Гоша vs Саня" sketch, drawn with PIL at 2x and cached.
from PIL import Image, ImageDraw, ImageFilter
import math

SW, SH = 1040, 2000          # sprite canvas (2x)
OL = (20, 18, 22)            # outline colour
LW = 10                      # outline width at 2x

def E(d, box, fill, w=LW):
    d.ellipse(box, fill=fill, outline=OL, width=w)

def R(d, box, fill, r=40, w=LW):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=OL, width=w)

def redmi(d, cx, cy, s=1.0):
    w, h = 150*s, 290*s
    R(d, (cx-w/2, cy-h/2, cx+w/2, cy+h/2), (55, 58, 66), r=int(22*s))
    d.rounded_rectangle((cx-w/2+12*s, cy-h/2+22*s, cx+w/2-12*s, cy+h/2-22*s), radius=int(8*s), fill=(40, 150, 230))
    # cracks
    for a, b in [((-0.3, -0.35), (0.1, 0.05)), ((0.1, 0.05), (0.35, -0.2)), ((0.1, 0.05), (-0.2, 0.4)), ((0.1, 0.05), (0.3, 0.35))]:
        d.line((cx+a[0]*w, cy+a[1]*h, cx+b[0]*w, cy+b[1]*h), fill=(235, 245, 255), width=int(5*s))
    # tape
    d.polygon([(cx-w/2-8*s, cy+h*0.15), (cx+w/2+8*s, cy+h*0.05), (cx+w/2+8*s, cy+h*0.15), (cx-w/2-8*s, cy+h*0.25)], fill=(240, 200, 60), outline=OL)

def iphone_duo(d, cx, cy, s=1.0):
    w, h = 140*s, 280*s; g = 6*s
    for k in (-1, 1):
        x = cx + k*(w/2 + g/2)
        R(d, (x-w/2, cy-h/2, x+w/2, cy+h/2), (215, 220, 228), r=int(30*s))
        d.rounded_rectangle((x-w/2+10*s, cy-h/2+12*s, x+w/2-10*s, cy+h/2-12*s), radius=int(22*s), fill=(25, 25, 35))
        d.rounded_rectangle((x-28*s, cy-h/2+20*s, x+28*s, cy-h/2+38*s), radius=int(9*s), fill=(5, 5, 8))
    # glue / duct tape across both
    d.rectangle((cx-w-g, cy-14*s, cx+w+g, cy+14*s), fill=(150, 150, 160), outline=OL, width=int(5*s))

def face(d, cx, cy, who, mouth, blink, expr, look):
    # eyes
    if who == 'G':
        for ex in (cx-95, cx+95):
            E(d, (ex-72, cy-90, ex+72, cy+80), (255, 255, 255))
            if blink:
                d.chord((ex-72, cy-90, ex+72, cy+80), 180, 360, fill=(240, 196, 150), outline=OL, width=LW)
                d.line((ex-72, cy-5, ex+72, cy-5), fill=OL, width=LW)
            else:
                px = ex + 26*look; py = cy - 2
                d.ellipse((px-30, py-30, px+30, py+30), fill=OL)
                d.ellipse((px-14, py-22, px+2, py-6), fill=(255, 255, 255))
        # brows
        if expr == 'angry':
            d.line((cx-170, cy-130, cx-40, cy-95), fill=OL, width=22); d.line((cx+170, cy-130, cx+40, cy-95), fill=OL, width=22)
        elif expr == 'smug':
            d.line((cx-165, cy-120, cx-35, cy-130), fill=OL, width=20); d.line((cx+35, cy-150, cx+165, cy-120), fill=OL, width=20)
        else:
            d.arc((cx-175, cy-170, cx-35, cy-90), 200, 330, fill=OL, width=20); d.arc((cx+35, cy-170, cx+175, cy-90), 210, 340, fill=OL, width=20)
        # nose
        d.ellipse((cx-28+10*look, cy+70, cx+30+10*look, cy+120), fill=(235, 170, 130), outline=OL, width=8)
        my = cy + 190
    else:
        if expr == 'dead':
            for ex in (cx-95, cx+95):
                d.line((ex-50, cy-50, ex+50, cy+50), fill=OL, width=22); d.line((ex-50, cy+50, ex+50, cy-50), fill=OL, width=22)
            d.ellipse((cx-26, cy+70, cx+28, cy+118), fill=(232, 178, 140), outline=OL, width=8)
            my = cy + 190
            d.ellipse((cx-70, my-25, cx+70, my+35), fill=(120, 25, 35), outline=OL, width=LW)
            d.rounded_rectangle((cx+5, my+10, cx+60, my+110), radius=25, fill=(230, 100, 110), outline=OL, width=8)
            return
        # sunglasses
        for ex in (cx-95, cx+95):
            d.rounded_rectangle((ex-82, cy-60, ex+82, cy+55), radius=34, fill=(15, 15, 22), outline=OL, width=LW)
            d.line((ex-45, cy-35, ex-10, cy-35), fill=(120, 130, 160), width=10)
        d.line((cx-13, cy-30, cx+13, cy-30), fill=OL, width=14)
        if expr == 'angry':
            d.line((cx-170, cy-110, cx-40, cy-80), fill=(150, 120, 40), width=20); d.line((cx+170, cy-110, cx+40, cy-80), fill=(150, 120, 40), width=20)
        elif expr == 'smug':
            d.line((cx-165, cy-95, cx-35, cy-100), fill=(150, 120, 40), width=18); d.line((cx+35, cy-125, cx+165, cy-95), fill=(150, 120, 40), width=18)
        d.ellipse((cx-26+8*look, cy+70, cx+28+8*look, cy+118), fill=(232, 178, 140), outline=OL, width=8)
        my = cy + 185
    # mouth
    mx = cx + 10*look
    if mouth == 0:
        if expr == 'smug':
            d.arc((mx-70, my-40, mx+70, my+30), 20, 160, fill=OL, width=12)
        elif expr == 'angry':
            d.line((mx-55, my, mx+55, my-6), fill=OL, width=12)
        else:
            d.arc((mx-55, my-30, mx+55, my+20), 30, 150, fill=OL, width=12)
    else:
        hh = [0, 28, 55, 85][mouth]; ww = [0, 60, 75, 90][mouth]
        d.ellipse((mx-ww, my-hh/2-10, mx+ww, my+hh), fill=(120, 25, 35), outline=OL, width=LW)
        if mouth >= 2:
            d.chord((mx-ww*0.6, my+hh*0.25, mx+ww*0.6, my+hh*0.95), 180, 360, fill=(230, 100, 110))
            d.rectangle((mx-ww*0.55, my-hh/2-4, mx+ww*0.55, my-hh/2+12), fill=(255, 255, 255))

def draw(who, mouth=0, blink=0, expr='normal', look=1, arm='hold'):
    im = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = SW//2
    if who == 'G':
        skin = (247, 208, 168); top = (46, 150, 80); stripe = (245, 245, 245); pants = (45, 50, 70); shoe = (240, 240, 240)
    else:
        skin = (240, 200, 165); top = (32, 32, 40); stripe = None; pants = (200, 180, 140); shoe = (250, 250, 250)
    # legs
    for k in (-1, 1):
        R(d, (cx+k*95-62, 1330, cx+k*95+62, 1880), pants, r=30)
        R(d, (cx+k*110-95, 1850, cx+k*110+95, 1960), shoe, r=45)
    # torso
    R(d, (cx-215, 760, cx+215, 1400), top, r=110)
    if stripe:
        d.line((cx, 790, cx, 1380), fill=(30, 110, 60), width=10)   # zipper
        d.rounded_rectangle((cx-40, 760, cx+40, 840), radius=20, fill=top, outline=OL, width=8)
    else:
        # hood + gold chain
        d.ellipse((cx-150, 720, cx+150, 860), fill=(45, 45, 55), outline=OL, width=LW)
        for k in range(15):
            a = math.pi*(0.15 + 0.7*k/14); x = cx + 135*math.cos(a); y = 820 + 160*math.sin(a)
            d.ellipse((x-14, y-14, x+14, y+14), fill=(250, 200, 50), outline=(120, 90, 10), width=4)
    # neck + head
    R(d, (cx-55, 680, cx+55, 800), skin, r=20)
    hy = 430
    if who == 'G':
        for ex in (cx-250, cx+250):
            E(d, (ex-62, hy-40, ex+62, hy+120), skin)
    E(d, (cx-260, hy-300, cx+260, hy+290), skin)
    # hair
    if who == 'G':
        d.chord((cx-262, hy-302, cx+262, hy+290), 192, 348, fill=(110, 70, 40), outline=OL, width=LW)
        for k in range(9):
            x = cx - 200 + k*50
            d.polygon([(x-30, hy-200 + abs(k-4)*14), (x, hy-300 + abs(k-4)*22 - 20), (x+30, hy-200 + abs(k-4)*14)], fill=(110, 70, 40), outline=OL)
    else:
        d.chord((cx-262, hy-302, cx+262, hy+290), 185, 355, fill=(245, 215, 95), outline=OL, width=LW)
        d.ellipse((cx-290, hy-380, cx+250, hy-120), fill=(245, 215, 95), outline=OL, width=LW)
        d.chord((cx-262, hy-302, cx+262, hy+290), 195, 345, fill=(245, 215, 95))
        for k in range(4):
            d.arc((cx-250+k*60, hy-360+k*10, cx+200, hy-120), 200, 300, fill=(205, 165, 50), width=9)
    face(d, cx, hy + 20, who, mouth, blink, expr, look)
    # arms + phone
    side = 1 if who == 'G' else -1          # phone hand faces the other character
    if arm in ('throw', 'none'):
        R(d, (cx-side*215-70, 820, cx-side*215+40, 1300), top, r=50)
        E(d, (cx-side*215-75, 1250, cx-side*215+45, 1370), skin)
        if arm == 'throw':
            sx, sy = cx + side*190, 850; px, py = cx + side*330, 420
        else:
            sx, sy = cx + side*190, 850; px, py = cx + side*240, 1300
        ang = math.atan2(py-sy, px-sx); nx, ny = -math.sin(ang)*55, math.cos(ang)*55
        d.polygon([(sx+nx, sy+ny), (px+nx, py+ny), (px-nx, py-ny), (sx-nx, sy-ny)], fill=top, outline=OL)
        E(d, (px-60, py-50, px+60, py+60), skin)
        return im
    if arm == 'show':
        px, py = cx + side*300, 820
    else:
        px, py = cx + side*150, 1080
    # far arm hanging
    R(d, (cx-side*215-70, 820, cx-side*215+40, 1300), top, r=50)
    E(d, (cx-side*215-75, 1250, cx-side*215+45, 1370), skin)
    # phone arm (polygon from shoulder to hand)
    sx, sy = cx + side*190, 850
    ang = math.atan2(py-sy, px-sx); nx, ny = -math.sin(ang)*55, math.cos(ang)*55
    d.polygon([(sx+nx, sy+ny), (px+nx, py+ny), (px-nx, py-ny), (sx-nx, sy-ny)], fill=top, outline=OL)
    if who == 'G': redmi(d, px, py - 40, 1.0)
    else: iphone_duo(d, px, py - 40, 1.0)
    E(d, (px-60, py-10, px+60, py+90), skin)
    return im

_cache = {}
def sprite(who, mouth, blink, expr, look, arm, h):
    k = (who, mouth, blink, expr, look, arm, h)
    if k not in _cache:
        if len(_cache) > 400: _cache.clear()
        im = draw(who, mouth, blink, expr, look, arm)
        w = int(SW*h/SH); _cache[k] = im.resize((w, h), Image.LANCZOS)
    return _cache[k]

# ---------- Хуйня: original purple blob creature ----------
def draw_h(mouth=0, blink=0, expr='normal', look=0, item=None):
    im = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = SW//2
    body = (160, 90, 200); dark = (120, 60, 160)
    # legs
    for k in (-1, 1):
        R(d, (cx+k*120-45, 1700, cx+k*120+45, 1900), dark, r=30)
        E(d, (cx+k*130-80, 1860, cx+k*130+80, 1960), (255, 120, 60))
    # backpack straps behind
    R(d, (cx-330, 1050, cx+330, 1500), (230, 70, 70), r=80)
    # lumpy body
    for bx, by, rx, ry in [(0, 1250, 380, 480), (-250, 1050, 160, 170), (240, 1000, 170, 180), (-40, 820, 230, 200), (180, 1500, 150, 140), (-220, 1480, 160, 150)]:
        E(d, (cx+bx-rx, by-ry, cx+bx+rx, by+ry), body)
    d.ellipse((cx-360, 820, cx+360, 1700), fill=body)
    for sx, sy, r in [(-200, 1350, 30), (150, 1150, 22), (240, 1420, 18), (-120, 980, 16), (60, 1560, 25)]:
        d.ellipse((cx+sx-r, sy-r, cx+sx+r, sy+r), fill=dark)
    # antenna
    d.line((cx+40, 650, cx+120, 430), fill=OL, width=12); E(d, (cx+80, 380, cx+170, 470), (255, 230, 60))
    # one big eye
    ey = 1020
    E(d, (cx-190, ey-170, cx+190, ey+170), (255, 255, 255))
    if blink:
        d.chord((cx-190, ey-170, cx+190, ey+170), 180, 360, fill=body, outline=OL, width=LW)
        d.line((cx-190, ey, cx+190, ey), fill=OL, width=LW)
    else:
        px = cx + 60*look
        E(d, (px-80, ey-80, px+80, ey+80), (60, 200, 90), 8)
        d.ellipse((px-40, ey-40, px+40, ey+40), fill=OL); d.ellipse((px-35, ey-50, px-5, ey-20), fill=(255, 255, 255))
    if expr == 'smug':
        d.chord((cx-195, ey-175, cx+195, ey+175), 200, 340, fill=body, outline=OL, width=LW)
    # mouth with teeth
    my = 1330
    hh = [10, 50, 90, 130][mouth]; ww = [120, 150, 170, 190][mouth]
    if mouth == 0:
        d.arc((cx-150, my-80, cx+150, my+40), 20, 160, fill=OL, width=14)
        for k in range(-2, 3): d.polygon([(cx+k*45-15, my+22), (cx+k*45+15, my+22), (cx+k*45, my+50)], fill=(255, 255, 240), outline=OL)
    else:
        d.ellipse((cx-ww, my-hh/2, cx+ww, my+hh), fill=(90, 20, 50), outline=OL, width=LW)
        for k in range(-3, 4):
            x = cx + k*ww/3.6
            d.polygon([(x-18, my-hh/2+4), (x+18, my-hh/2+4), (x, my-hh/2+40)], fill=(255, 255, 240), outline=OL)
        d.chord((cx-ww*0.6, my+hh*0.3, cx+ww*0.6, my+hh), 180, 360, fill=(230, 100, 130))
    if item == 'iphone':
        iphone_duo(d, cx, my + 10, 0.9)
    if item == 'medal':
        d.line((cx-120, 1450, cx, 1600), fill=(220, 40, 40), width=24); d.line((cx+120, 1450, cx, 1600), fill=(40, 80, 220), width=24)
        E(d, (cx-80, 1560, cx+80, 1720), (250, 200, 50))
        d.text((cx-22, 1590), '1', fill=OL, font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 90))
    return im

from PIL import ImageFont
_hcache = {}
def sprite_h(mouth, blink, expr, look, item, h):
    k = (mouth, blink, expr, look, item, h)
    if k not in _hcache:
        if len(_hcache) > 300: _hcache.clear()
        im = draw_h(mouth, blink, expr, look, item); w = int(SW*h/SH); _hcache[k] = im.resize((w, h), Image.LANCZOS)
    return _hcache[k]

# ---------- creepy Хуйня v2: tall black spindly thing, four arms, glowing red eyes, jagged grin ----------
def draw_creep(mouth=0, blink=0, expr='normal', tilt=0, item=None):
    im = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = SW//2
    ink = (18, 14, 22); edge = (60, 50, 70)
    # legs (bent, spindly)
    for k in (-1, 1):
        d.line([(cx+k*40, 1150), (cx+k*190, 1500), (cx+k*110, 1960)], fill=ink, width=34, joint='curve')
        d.line([(cx+k*110, 1960), (cx+k*200, 1975)], fill=ink, width=26)
    # torso (thin, hunched)
    d.polygon([(cx-90, 640), (cx+90, 640), (cx+70, 1180), (cx-70, 1180)], fill=ink, outline=edge)
    for r in range(5): d.line((cx-60, 720+r*80, cx+60, 735+r*80), fill=edge, width=6)   # ribs
    # four long arms with claws
    for k in (-1, 1):
        for j, (ex, ey, hx, hy) in enumerate([(300, 820, 420, 1180), (250, 980, 330, 1400)]):
            d.line([(cx+k*80, 700+j*120), (cx+k*ex, ey), (cx+k*hx, hy)], fill=ink, width=26 - j*4, joint='curve')
            for c in range(4):
                d.line((cx+k*hx, hy, cx+k*(hx+30+c*14), hy+70+c*8), fill=ink, width=8)
    if item == 'medal':
        d.line((cx-70, 700, cx, 860), fill=(220, 40, 40), width=20); d.line((cx+70, 700, cx, 860), fill=(40, 80, 220), width=20)
        d.ellipse((cx-60, 830, cx+60, 950), fill=(250, 200, 50), outline=OL, width=8)
    # head (tilted oval) on a long neck
    hc = Image.new('RGBA', (700, 760), (0, 0, 0, 0)); h = ImageDraw.Draw(hc); hx, hy = 350, 380
    for s in range(9):   # spiky hair
        a = math.pi*(1.05 + 0.9*s/8); h.polygon([(hx+200*math.cos(a)-25, hy+250*math.sin(a)), (hx+330*math.cos(a), hy+360*math.sin(a)), (hx+200*math.cos(a)+25, hy+250*math.sin(a))], fill=ink)
    h.ellipse((hx-230, hy-290, hx+230, hy+290), fill=ink, outline=edge, width=8)
    for ex in (hx-95, hx+95):
        if blink: h.line((ex-55, hy-60, ex+55, hy-60), fill=(230, 40, 40), width=12)
        else:
            h.ellipse((ex-70, hy-120, ex+70, hy+10), fill=(120, 10, 10))
            h.ellipse((ex-50, hy-100, ex+50, hy-10), fill=(255, 50, 40))
            h.ellipse((ex-16, hy-72, ex+16, hy-38), fill=(255, 230, 200))
    if expr == 'smug':
        for ex in (hx-95, hx+95): h.polygon([(ex-80, hy-140), (ex+80, hy-90), (ex+80, hy-140)], fill=ink)
    my = hy + 120; ww = 170; hh = [18, 60, 110, 170][mouth]
    h.ellipse((hx-ww, my-hh/2, hx+ww, my+hh/2+10), fill=(90, 0, 10))
    for k in range(9):   # jagged teeth top & bottom
        x = hx - ww + 20 + k*(2*ww-40)/8
        h.polygon([(x-16, my-hh/2+2), (x+16, my-hh/2+2), (x, my-hh/2+46)], fill=(245, 240, 225))
        if mouth: h.polygon([(x-16, my+hh/2+8), (x+16, my+hh/2+8), (x, my+hh/2-34)], fill=(245, 240, 225))
    if item == 'iphone':
        iphone_duo(h, hx, my, 0.8)
    hc = hc.rotate(tilt, resample=Image.BICUBIC)
    d.line((cx, 680, cx, 560), fill=ink, width=40)
    im.paste(hc, (cx-350, -40), hc)
    return im

def draw_teacher(mouth=0, blink=0, expr='normal'):
    im = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = SW//2
    skin = (245, 205, 170)
    for k in (-1, 1): R(d, (cx+k*90-62, 1280, cx+k*90+62, 1880), (80, 60, 45), r=30)
    for k in (-1, 1): R(d, (cx+k*90-55, 1840, cx+k*90+55, 1960), (40, 30, 30), r=30)
    R(d, (cx-220, 760, cx+220, 1330), (110, 80, 55), r=100)
    d.polygon([(cx-60, 770), (cx, 900), (cx+60, 770)], fill=(240, 240, 240), outline=OL); d.polygon([(cx-18, 800), (cx+18, 800), (cx+10, 1000), (cx-10, 1000)], fill=(180, 30, 40))
    for k in (-1, 1):
        R(d, (cx+k*215-55, 800, cx+k*215+55, 1250), (110, 80, 55), r=50); E(d, (cx+k*215-55, 1200, cx+k*215+55, 1310), skin)
    d.line((cx+215, 1250, cx+420, 820), fill=(140, 90, 40), width=18)    # pointer
    R(d, (cx-50, 690, cx+50, 800), skin, r=20)
    hy = 430
    E(d, (cx-240, hy-270, cx+240, hy+280), skin)
    for k in (-1, 1): E(d, (cx+k*215-60, hy-60, cx+k*215+60, hy+110), (200, 200, 205))
    d.arc((cx-80, hy-230, cx+20, hy-150), 200, 340, fill=(210, 170, 140), width=8)
    for ex in (cx-95, cx+95):
        d.ellipse((ex-75, hy-40, ex+75, hy+90), outline=OL, width=12)
        if blink: d.line((ex-40, hy+25, ex+40, hy+25), fill=OL, width=10)
        else: d.ellipse((ex-22, hy+2, ex+22, hy+46), fill=OL)
    d.line((cx-20, hy+25, cx+20, hy+25), fill=OL, width=10)
    d.chord((cx-110, hy+95, cx+110, hy+190), 180, 360, fill=(150, 150, 155), outline=OL, width=8)
    if expr == 'angry': d.line((cx-160, hy-80, cx-40, hy-50), fill=OL, width=16); d.line((cx+160, hy-80, cx+40, hy-50), fill=OL, width=16)
    my = hy + 195
    if mouth == 0: d.line((cx-50, my, cx+50, my), fill=OL, width=12)
    else:
        hh = [0, 30, 55, 80][mouth]; d.ellipse((cx-60, my-hh/2, cx+60, my+hh/2+8), fill=(140, 30, 50), outline=OL, width=LW)
    return im

_c2 = {}
def sprite2(kind, mouth, blink, expr, extra, h):
    k = (kind, mouth, blink, expr, extra, h)
    if k not in _c2:
        if len(_c2) > 300: _c2.clear()
        im = draw_creep(mouth, blink, expr, extra[0], extra[1]) if kind == 'C' else draw_teacher(mouth, blink, expr)
        w = int(SW*h/SH); _c2[k] = im.resize((w, h), Image.LANCZOS)
    return _c2[k]
