import math
from engine2 import *
PARTS = {
 'head': [(0, 0, 8, 8, 8, -4, 0, -4, 0), (32, 0, 8, 8, 8, -4, 0, -4, 0.5)],
 'body': [(16, 16, 8, 12, 4, -4, -12, -2, 0), (16, 32, 8, 12, 4, -4, -12, -2, 0.25)],
 'rarm': [(40, 16, 3, 12, 4, -2, -10, -2, 0), (40, 32, 3, 12, 4, -2, -10, -2, 0.25)],
 'larm': [(32, 48, 3, 12, 4, -1, -10, -2, 0), (48, 48, 3, 12, 4, -1, -10, -2, 0.25)],
 'rleg': [(0, 16, 4, 12, 4, -2, -12, -2, 0), (0, 32, 4, 12, 4, -2, -12, -2, 0.25)],
 'lleg': [(16, 48, 4, 12, 4, -2, -12, -2, 0), (0, 48, 4, 12, 4, -2, -12, -2, 0.25)]}
PIVOT = {'head': (0, 24, 0), 'body': (0, 24, 0), 'rarm': (-5, 22, 0), 'larm': (5, 22, 0), 'rleg': (-2, 12, 0), 'lleg': (2, 12, 0)}
def build_borya(E):
    for k, boxes in PARTS.items():
        v = []
        for (u, vv, w, h, d, x0, y0, z0, inf) in boxes: v += skin_box(u, vv, w, h, d, x0, y0, z0, inf)
        E.mesh('b_'+k, v)
    u0, v0, u1, v1 = tile_uv('sword')
    E.mesh('sword', quad([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], (u0, v0, u1, v1), (0, 0, 1)) + quad([(1, 0, 0.002), (0, 0, 0.002), (0, 1, 0.002), (1, 1, 0.002)], (u1, v0, u0, v1), (0, 0, -1)))
def pose(t=0.0, pos=(0, 1, 0), yaw=0.0, gait=0.0, speed=7.0, head_yaw=0.0, head_pitch=0.0, head_roll=0.0, wave=0.0, swing=None, jump=0.0, sword=False,
         lean=0.0, idle=1.0, arms_up=0.0, crouch=0.0):
    """gait 0=stand 1=walk 2=run ; natural motion with bob, counter swing, breathing"""
    k = 1/16; ph = t*speed
    amp = 0.55*min(gait, 1) + 0.35*max(0, gait-1)
    bob = abs(math.sin(ph))*0.06*gait + 0.008*math.sin(t*2.2)*idle
    sway = 0.05*math.sin(ph)*min(gait, 1)
    base = T(pos[0], pos[1] + jump - crouch*0.15, pos[2]) @ RY(yaw) @ T(0, bob, 0) @ RX(lean + 0.18*max(0, gait-1)) @ RZ(sway*0.3)
    def P(n): x, y, z = PIVOT[n]; return T(x*k, y*k, z*k)
    sw = math.sin(ph)*amp
    d = [('b_body', base @ P('body') @ RY(-sway))]
    hy = head_yaw + 0.04*math.sin(t*1.3)*idle; hp = head_pitch + 0.03*math.sin(t*1.7)*idle - 0.08*max(0, gait-1)
    d.append(('b_head', base @ P('head') @ RY(hy) @ RX(-hp) @ RZ(head_roll)))
    lk = 0.6*crouch
    d.append(('b_rleg', base @ P('rleg') @ RX(sw - lk)))
    d.append(('b_lleg', base @ P('lleg') @ RX(-sw - lk)))
    breath = 0.04*math.sin(t*2.2)*idle
    ra = base @ P('rarm') @ RX(-sw*1.1 - arms_up*2.6) @ RZ(0.06 + breath)
    if wave: ra = base @ P('rarm') @ RZ(-2.5 - 0.35*math.sin(wave)) @ RX(0.15)
    if swing is not None:
        s = max(0.0, min(1.0, swing)); e = s*s*(3-2*s)
        ra = base @ P('rarm') @ RX(-2.6 + 2.9*e) @ RY(-0.6 + 0.9*e) @ RZ(0.1)
    d.append(('b_rarm', ra))
    d.append(('b_larm', base @ P('larm') @ RX(sw*1.1 - arms_up*2.6) @ RZ(-0.06 - breath)))
    if sword: d.append(('sword', ra @ T(-0.5*k, -11*k, -0.5*k) @ RX(-1.57) @ RZ(0.785) @ T(-0.18, -0.18, 0) @ S(0.9)))
    return d
