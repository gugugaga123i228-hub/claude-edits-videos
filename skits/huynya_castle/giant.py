# Stone king statue ("мама Хуйни") with poseable arm/leg, eyes glow, mouth
import math
from PIL import Image, ImageDraw, ImageFilter
OL = (16, 18, 28)
ST = (128, 140, 165); ST2 = (98, 110, 135); ST3 = (160, 172, 195)
def _poly_limb(d, p0, p1, w0, w1, fill):
    ang = math.atan2(p1[1]-p0[1], p1[0]-p0[0]); nx, ny = -math.sin(ang), math.cos(ang)
    pts = [(p0[0]+nx*w0, p0[1]+ny*w0), (p1[0]+nx*w1, p1[1]+ny*w1), (p1[0]-nx*w1, p1[1]-ny*w1), (p0[0]-nx*w0, p0[1]-ny*w0)]
    d.polygon(pts, fill=fill, outline=OL); d.line(pts + [pts[0]], fill=OL, width=10)
    d.ellipse((p1[0]-w1, p1[1]-w1, p1[0]+w1, p1[1]+w1), fill=fill, outline=OL, width=10)
def draw_giant(arm=0.0, leg=0.0, eyes=0.0, mouth=0, head=0.0, smile=False):
    """canvas 1400x2000. arm 0..1 lifts right hand; leg 0..1 bends left knee; eyes 0..1 glow; head -1..1 tilt"""
    W, H = 1400, 2000; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = W//2
    # legs (seated: thighs forward/down)
    for side in (-1, 1):
        kx = cx + side*230; ky = 1500
        if side == -1: ky -= int(120*leg); kx -= int(40*leg)
        _poly_limb(d, (cx + side*150, 1250), (kx, ky), 120, 105, ST2)
        _poly_limb(d, (kx, ky), (kx + side*20, 1900), 100, 85, ST2)
        d.rounded_rectangle((kx + side*20 - 150, 1870, kx + side*20 + 150, 1990), radius=40, fill=ST2, outline=OL, width=10)
    # robe / torso
    d.polygon([(cx-330, 620), (cx+330, 620), (cx+420, 1330), (cx-420, 1330)], fill=ST, outline=OL)
    d.line([(cx-330, 620), (cx+330, 620), (cx+420, 1330), (cx-420, 1330), (cx-330, 620)], fill=OL, width=12)
    for k in range(-3, 4): d.line((cx + k*70, 700, cx + k*95, 1320), fill=ST2, width=8)
    d.rectangle((cx-360, 1000, cx+360, 1060), fill=(150, 125, 60), outline=OL, width=10)  # belt
    d.ellipse((cx-60, 990, cx+60, 1070), fill=(190, 160, 70), outline=OL, width=8)
    # shoulders pads
    for side in (-1, 1): d.ellipse((cx + side*330 - 140, 560, cx + side*330 + 140, 760), fill=ST3, outline=OL, width=12)
    # left arm resting
    _poly_limb(d, (cx-380, 680), (cx-520, 1050), 95, 80, ST)
    _poly_limb(d, (cx-520, 1050), (cx-560, 1250), 80, 70, ST)
    d.ellipse((cx-640, 1220, cx-480, 1360), fill=ST3, outline=OL, width=10)
    # right arm, lifts with `arm`
    ex, ey = cx+520, 1050 - int(160*arm)
    _poly_limb(d, (cx+380, 680), (ex, ey), 95, 80, ST)
    hx = ex + int(40 - 60*arm); hy = ey + int(200 - 520*arm)
    _poly_limb(d, (ex, ey), (hx, hy), 80, 70, ST)
    d.ellipse((hx-85, hy-75, hx+85, hy+75), fill=ST3, outline=OL, width=10)
    if arm > 0.5:
        for f in range(4): d.line((hx-60 + f*40, hy-60, hx-70 + f*45, hy-150), fill=OL, width=36); d.line((hx-60 + f*40, hy-60, hx-70 + f*45, hy-150), fill=ST3, width=22)
    # head
    hcx, hcy = cx + int(30*head), 420
    hd = Image.new('RGBA', (700, 700), (0, 0, 0, 0)); h = ImageDraw.Draw(hd); c = 350
    h.rounded_rectangle((c-200, c-230, c+200, c+200), radius=120, fill=ST3, outline=OL, width=12)
    h.polygon([(c-190, c+120), (c+190, c+120), (c+120, c+340), (c, c+380), (c-120, c+340)], fill=ST2, outline=OL)  # beard
    for k in range(-2, 3): h.line((c + k*55, c+150, c + k*45, c+340), fill=OL, width=6)
    h.line((c-170, c-150, c-120, c-120), fill=ST2, width=6); h.line((c+140, c+20, c+170, c+70), fill=ST2, width=6)
    # crown
    h.polygon([(c-210, c-200), (c-210, c-330), (c-130, c-250), (c-60, c-360), (c, c-260), (c+60, c-360), (c+130, c-250), (c+210, c-330), (c+210, c-200)], fill=(205, 170, 60), outline=OL)
    h.line([(c-210, c-200), (c-210, c-330), (c-130, c-250), (c-60, c-360), (c, c-260), (c+60, c-360), (c+130, c-250), (c+210, c-330), (c+210, c-200), (c-210, c-200)], fill=OL, width=10)
    for gx in (-120, 0, 120): h.ellipse((c+gx-22, c-260, c+gx+22, c-216), fill=(200, 40, 50), outline=OL, width=5)
    # brows + eyes
    h.line((c-160, c-80, c-50, c-50), fill=OL, width=18); h.line((c+160, c-80, c+50, c-50), fill=OL, width=18)
    for sx in (-1, 1):
        ex_, ey_ = c + sx*100, c-10
        h.ellipse((ex_-55, ey_-35, ex_+55, ey_+35), fill=(30, 34, 50), outline=OL, width=8)
        if eyes > 0:
            g = int(255*eyes); h.ellipse((ex_-45, ey_-28, ex_+45, ey_+28), fill=(g, int(40*eyes), int(30*eyes)))
            h.ellipse((ex_-15, ey_-12, ex_+5, ey_+6), fill=(255, 230, 220))
    h.polygon([(c, c-10), (c-30, c+60), (c+30, c+60)], fill=ST2, outline=OL)
    if mouth or smile:
        mh = [0, 30, 55, 80][mouth]
        if smile: h.arc((c-90, c+20, c+90, c+110), 10, 170, fill=OL, width=12)
        if mouth: h.ellipse((c-70, c+75-mh/2, c+70, c+85+mh/2), fill=(40, 20, 30), outline=OL, width=8)
    else: h.line((c-70, c+80, c+70, c+80), fill=OL, width=12)
    hd = hd.rotate(-8*head, resample=Image.BICUBIC)
    im.alpha_composite(hd, (hcx - 350, hcy - 350))
    if eyes > 0.05:
        glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        for sx in (-1, 1): gd.ellipse((hcx + sx*100 - 120, hcy - 10 - 90, hcx + sx*100 + 120, hcy - 10 + 90), fill=(255, 30, 20, int(170*eyes)))
        im = Image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)), im)
        im.alpha_composite(Image.new('RGBA', (1, 1)), (0, 0))
    return im
EYE_OFF = [(-100 + 700 - 700, 410), (100, 410)]  # relative to canvas center x, y in canvas px
