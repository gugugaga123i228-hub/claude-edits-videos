import numpy as np, moderngl, math
from PIL import Image
import tex
IDX = tex.build()
ATL = 256.0
VS = '''#version 330
uniform mat4 vp; uniform mat4 model;
in vec3 in_pos; in vec2 in_uv; in float in_shade;
out vec2 uv; out float shade; out float dist; out vec3 wpos;
void main(){ vec4 w = model*vec4(in_pos,1.0); wpos=w.xyz; gl_Position = vp*w; uv=in_uv; shade=in_shade; dist=gl_Position.w; }'''
FS = '''#version 330
uniform sampler2D tex; uniform float light; uniform vec3 fogc; uniform float fogn; uniform float fogf; uniform vec3 tint; uniform float eyeglow;
in vec2 uv; in float shade; in float dist; in vec3 wpos; out vec4 f;
void main(){ vec4 c = texture(tex, uv); if(c.a<0.5) discard;
 bool eye = uv.y < 0.25 && uv.x < 0.25 && c.r>0.8 && c.g>0.7 && c.b<0.45;
 vec3 col = c.rgb*shade*light*tint;
 if(eye) col = mix(col, c.rgb*1.15, eyeglow);
 float fg = clamp((dist-fogn)/(fogf-fogn),0.0,1.0); f = vec4(mix(col,fogc,fg),1.0); }'''
SVS = '''#version 330
in vec2 p; out vec2 q; void main(){ q=p; gl_Position=vec4(p,0.9999,1.0);} '''
SFS = '''#version 330
uniform vec3 top; uniform vec3 hor; in vec2 q; out vec4 f; void main(){ float k=clamp(q.y*0.5+0.5,0.0,1.0); f=vec4(mix(hor,top,pow(k,0.8)),1.0);} '''
SH = {'top': 1.0, 'bottom': 0.5, 'n': 0.8, 's': 0.8, 'e': 0.62, 'w': 0.62}
def tile_uv(name, sub=None):
    x, y = IDX[name]; return (x/ATL, y/ATL, (x+16)/ATL, (y+16)/ATL)
def quad(p0, p1, p2, p3, uvr, shade, flipu=False):
    # p0 bottom-left, p1 bottom-right, p2 top-right, p3 top-left ; uvr=(u0,v0,u1,v1) v0=top in image
    u0, v0, u1, v1 = uvr
    if flipu: u0, u1 = u1, u0
    uv = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
    P = [p0, p1, p2, p3]; out = []
    for i in (0, 1, 2, 0, 2, 3): out.append((*P[i], *uv[i], shade))
    return out
def cube_faces(x, y, z, faces, uvs, s=1.0, x1=None, y1=None, z1=None):
    X0, Y0, Z0 = x, y, z; X1 = x1 if x1 is not None else x+s; Y1 = y1 if y1 is not None else y+s; Z1 = z1 if z1 is not None else z+s
    v = []
    if 'top' in faces: v += quad((X0, Y1, Z1), (X1, Y1, Z1), (X1, Y1, Z0), (X0, Y1, Z0), uvs['top'], SH['top'])
    if 'bottom' in faces: v += quad((X0, Y0, Z0), (X1, Y0, Z0), (X1, Y0, Z1), (X0, Y0, Z1), uvs['bottom'], SH['bottom'])
    if 's' in faces: v += quad((X0, Y0, Z1), (X1, Y0, Z1), (X1, Y1, Z1), (X0, Y1, Z1), uvs['s'], SH['s'])   # +Z
    if 'n' in faces: v += quad((X1, Y0, Z0), (X0, Y0, Z0), (X0, Y1, Z0), (X1, Y1, Z0), uvs['n'], SH['n'])   # -Z
    if 'e' in faces: v += quad((X1, Y0, Z1), (X1, Y0, Z0), (X1, Y1, Z0), (X1, Y1, Z1), uvs['e'], SH['e'])   # +X
    if 'w' in faces: v += quad((X0, Y0, Z0), (X0, Y0, Z1), (X0, Y1, Z1), (X0, Y1, Z0), uvs['w'], SH['w'])   # -X
    return v
def skin_box(u, v, w, h, d, x0, y0, z0, inflate=0.0):
    # pixel units -> blocks (/16). front=+Z ('s'). skin atlas origin (0,192)
    U = lambda a: a/ATL; V = lambda b: (192+b)/ATL
    r = lambda a, b, c, dd: (U(a), V(b), U(a+c), V(b+dd))
    uvs = {'top': r(u+d, v, w, d), 'bottom': r(u+d+w, v, w, d), 'w': r(u, v+d, d, h), 's': r(u+d, v+d, w, h), 'e': r(u+d+w, v+d, d, h), 'n': r(u+2*d+w, v+d, w, h)}
    i = inflate; k = 1/16
    return cube_faces((x0-i)*k, (y0-i)*k, (z0-i)*k, ['top', 'bottom', 's', 'n', 'e', 'w'], uvs, x1=(x0+w+i)*k, y1=(y0+h+i)*k, z1=(z0+d+i)*k)
def persp(fov, asp, n, f):
    t = 1/math.tan(math.radians(fov)/2); m = np.zeros((4, 4), 'f4')
    m[0, 0] = t/asp; m[1, 1] = t; m[2, 2] = (f+n)/(n-f); m[2, 3] = 2*f*n/(n-f); m[3, 2] = -1; return m
def lookat(eye, tgt, up=(0, 1, 0)):
    eye, tgt, up = map(lambda a: np.array(a, 'f4'), (eye, tgt, up))
    f = tgt-eye; f /= np.linalg.norm(f); s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f)
    m = np.eye(4, dtype='f4'); m[0, :3] = s; m[1, :3] = u; m[2, :3] = -f; m[:3, 3] = -m[:3, :3] @ eye; return m
def T(x, y, z): m = np.eye(4, dtype='f4'); m[:3, 3] = (x, y, z); return m
def RX(a): c, s = math.cos(a), math.sin(a); m = np.eye(4, dtype='f4'); m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c; return m
def RY(a): c, s = math.cos(a), math.sin(a); m = np.eye(4, dtype='f4'); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m
def RZ(a): c, s = math.cos(a), math.sin(a); m = np.eye(4, dtype='f4'); m[0, 0] = c; m[0, 1] = -s; m[1, 0] = s; m[1, 1] = c; return m
def S(k): m = np.eye(4, dtype='f4'); m[0, 0] = m[1, 1] = m[2, 2] = k; return m
class Engine:
    def __init__(self, W=1080, H=1080):
        self.W, self.H = W, H
        self.ctx = moderngl.create_standalone_context(backend='egl')
        self.fbo = self.ctx.simple_framebuffer((W, H), components=4); self.fbo.use()
        img = Image.open('atlas.png').convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM)
        self.tex = self.ctx.texture((256, 256), 4, img.tobytes()); self.tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.prog = self.ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.sky = self.ctx.program(vertex_shader=SVS, fragment_shader=SFS)
        q = np.array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1], 'f4')
        self.skyvao = self.ctx.vertex_array(self.sky, [(self.ctx.buffer(q.tobytes()), '2f', 'p')])
        self.meshes = {}
    def mesh(self, name, verts):
        a = np.array(verts, 'f4')
        a[:, 4] = 1.0 - a[:, 4]   # flip v for GL
        vbo = self.ctx.buffer(a.tobytes())
        self.meshes[name] = self.ctx.vertex_array(self.prog, [(vbo, '3f 2f 1f', 'in_pos', 'in_uv', 'in_shade')])
    def frame(self, cam, draws, env):
        ctx = self.ctx; ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE)
        self.fbo.clear(0, 0, 0, 1)
        ctx.disable(moderngl.DEPTH_TEST); self.sky['top'].value = env['sky_top']; self.sky['hor'].value = env['sky_hor']; self.skyvao.render(); ctx.enable(moderngl.DEPTH_TEST)
        vp = persp(cam.get('fov', 60), self.W/self.H, 0.05, 300) @ lookat(cam['eye'], cam['tgt'])
        self.prog['vp'].write(vp.T.copy().tobytes()); self.tex.use(0); self.prog['tex'].value = 0
        self.prog['light'].value = env['light']; self.prog['fogc'].value = env['sky_hor']; self.prog['fogn'].value = env.get('fogn', 30.0); self.prog['fogf'].value = env.get('fogf', 70.0)
        self.prog['tint'].value = env.get('tint', (1, 1, 1)); self.prog['eyeglow'].value = env.get('eyeglow', 0.0)
        for name, M in draws:
            self.prog['model'].write(M.T.copy().tobytes()); self.meshes[name].render()
        return Image.frombytes('RGBA', (self.W, self.H), self.fbo.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM).convert('RGB')
# ---------------- Боря model ----------------
PARTS = {
 'head': [(0, 0, 8, 8, 8, -4, 0, -4, 0), (32, 0, 8, 8, 8, -4, 0, -4, 0.5)],
 'body': [(16, 16, 8, 12, 4, -4, -12, -2, 0), (16, 32, 8, 12, 4, -4, -12, -2, 0.25)],
 'rarm': [(40, 16, 3, 12, 4, -2, -10, -2, 0), (40, 32, 3, 12, 4, -2, -10, -2, 0.25)],
 'larm': [(32, 48, 3, 12, 4, -1, -10, -2, 0), (48, 48, 3, 12, 4, -1, -10, -2, 0.25)],
 'rleg': [(0, 16, 4, 12, 4, -2, -12, -2, 0), (0, 32, 4, 12, 4, -2, -12, -2, 0.25)],
 'lleg': [(16, 48, 4, 12, 4, -2, -12, -2, 0), (0, 48, 4, 12, 4, -2, -12, -2, 0.25)],
}
PIVOT = {'head': (0, 24, 0), 'body': (0, 24, 0), 'rarm': (-5, 22, 0), 'larm': (5, 22, 0), 'rleg': (-2, 12, 0), 'lleg': (2, 12, 0)}
def build_borya(E):
    for k, boxes in PARTS.items():
        v = []
        for (u, vv, w, h, d, x0, y0, z0, inf) in boxes: v += skin_box(u, vv, w, h, d, x0, y0, z0, inf)
        E.mesh('b_'+k, v)
    # sword item: flat textured quad both sides
    u0, v0, u1, v1 = tile_uv('sword'); s = 1.0
    E.mesh('sword', quad((0, 0, 0), (s, 0, 0), (s, s, 0), (0, s, 0), (u0, v0, u1, v1), 1.0) + quad((s, 0, 0.001), (0, 0, 0.001), (0, s, 0.001), (s, s, 0.001), (u1, v0, u0, v1), 0.8))
def borya_draws(pos=(0, 0, 0), yaw=0.0, walk=0.0, walkamp=0.0, head_yaw=0.0, head_pitch=0.0, wave=0.0, swing=None, jump=0.0, scale=1.0, sword=False, rarm_raise=0.0):
    k = 1/16
    base = T(pos[0], pos[1]+jump, pos[2]) @ RY(yaw) @ S(scale)
    sw = math.sin(walk)*walkamp
    def P(name): x, y, z = PIVOT[name]; return T(x*k, y*k, z*k)
    d = []
    d.append(('b_body', base @ P('body')))
    d.append(('b_head', base @ P('head') @ RY(head_yaw) @ RX(-head_pitch)))
    d.append(('b_rleg', base @ P('rleg') @ RX(sw)))
    d.append(('b_lleg', base @ P('lleg') @ RX(-sw)))
    ra = base @ P('rarm') @ RX(-sw*0.8 - rarm_raise) @ RZ(0.05)
    if wave: ra = base @ P('rarm') @ RZ(-2.6) @ RX(0.0) @ RY(0) @ RZ(0.35*math.sin(wave))
    if swing is not None: ra = base @ P('rarm') @ RX(-1.2 - 1.6*math.sin(min(1, swing)*math.pi)) @ RY(-0.3*math.sin(min(1, swing)*math.pi))
    d.append(('b_rarm', ra))
    d.append(('b_larm', base @ P('larm') @ RX(sw*0.8) @ RZ(-0.05)))
    if sword: d.append(('sword', ra @ T(-0.5*k, -11*k, 0) @ RX(-1.5) @ RZ(0.785) @ T(-0.15, -0.15, 0) @ S(0.85)))
    return d
