import numpy as np, moderngl, math
from PIL import Image
import tex
IDX = tex.build(); ATL = 256.0
VS = '''#version 330
uniform mat4 vp; uniform mat4 model; uniform mat4 lvp;
in vec3 in_pos; in vec2 in_uv; in vec3 in_n; in float in_ao;
out vec2 uv; out vec3 n; out float ao; out vec4 lpos; out float dist; out vec3 wp;
void main(){ vec4 w = model*vec4(in_pos,1.0); wp=w.xyz; gl_Position = vp*w; uv=in_uv; n=normalize(mat3(model)*in_n); ao=in_ao; lpos=lvp*w; dist=gl_Position.w; }'''
FS = '''#version 330
uniform sampler2D tex; uniform sampler2D shadow; uniform vec3 sundir; uniform vec3 suncol; uniform vec3 amb; uniform vec3 fogc;
uniform float fogn; uniform float fogf; uniform float eyeglow; uniform float shadow_on; uniform float emis;
in vec2 uv; in vec3 n; in float ao; in vec4 lpos; in float dist; in vec3 wp; out vec4 f;
float sh(){ vec3 p = lpos.xyz/lpos.w*0.5+0.5; if(p.x<0.0||p.x>1.0||p.y<0.0||p.y>1.0) return 1.0; float s=0.0; vec2 ts=1.0/vec2(textureSize(shadow,0));
 for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++){ float d=texture(shadow,p.xy+vec2(x,y)*ts).r; s += (p.z-0.0015>d)?0.0:1.0; } return s/9.0; }
void main(){ vec4 c = texture(tex, uv); if(c.a<0.5) discard;
 bool eye = uv.y < 0.25 && uv.x < 0.25 && c.r>0.8 && c.g>0.7 && c.b<0.45;
 float d = max(dot(normalize(n), normalize(sundir)), 0.0); float s = shadow_on>0.5 ? sh() : 1.0;
 vec3 lit = amb*ao + suncol*d*s*(0.5+0.5*ao);
 vec3 col = c.rgb*lit;
 if(eye) col = mix(col, c.rgb*2.2, eyeglow);
 col += c.rgb*emis;
 float fg = clamp((dist-fogn)/(fogf-fogn),0.0,1.0); f = vec4(mix(col,fogc,fg*fg),1.0); }'''
DVS = '''#version 330
uniform mat4 lvp; uniform mat4 model; in vec3 in_pos; in vec2 in_uv; out vec2 uv; void main(){ gl_Position = lvp*model*vec4(in_pos,1.0); uv=in_uv; }'''
DFS = '''#version 330
uniform sampler2D tex; in vec2 uv; void main(){ if(texture(tex,uv).a<0.5) discard; }'''
SVS = '''#version 330
in vec2 p; out vec2 q; void main(){ q=p; gl_Position=vec4(p,0.9999,1.0);} '''
SFS = '''#version 330
uniform vec3 top; uniform vec3 hor; uniform vec2 sunp; uniform vec3 sunc; uniform float sunsz; uniform float stars; in vec2 q; out vec4 f;
float h(vec2 x){ return fract(sin(dot(x,vec2(12.9898,78.233)))*43758.5453); }
void main(){ float k=clamp(q.y*0.5+0.5,0.0,1.0); vec3 c=mix(hor,top,pow(k,0.7));
 float d=length(q-sunp); c += sunc*(exp(-d*d/(sunsz*sunsz))*1.0 + exp(-d*3.0)*0.35);
 if(stars>0.0){ vec2 g=floor(q*260.0); float r=h(g); if(r>0.996) c+=vec3(stars)*(r-0.996)*250.0; }
 f=vec4(c,1.0);} '''
def tile_uv(name):
    x, y = IDX[name]; return (x/ATL, y/ATL, (x+16)/ATL, (y+16)/ATL)
NRM = {'top': (0, 1, 0), 'bottom': (0, -1, 0), 's': (0, 0, 1), 'n': (0, 0, -1), 'e': (1, 0, 0), 'w': (-1, 0, 0)}
def quad(P, uvr, nrm, ao=(1, 1, 1, 1), flipu=False):
    u0, v0, u1, v1 = uvr
    if flipu: u0, u1 = u1, u0
    uv = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]; out = []
    order = (0, 1, 2, 0, 2, 3) if ao[0]+ao[2] >= ao[1]+ao[3] else (0, 1, 3, 1, 2, 3)
    for i in order: out.append((*P[i], *uv[i], *nrm, ao[i]))
    return out
def face_pts(X0, Y0, Z0, X1, Y1, Z1, f):
    return {'top': [(X0, Y1, Z1), (X1, Y1, Z1), (X1, Y1, Z0), (X0, Y1, Z0)], 'bottom': [(X0, Y0, Z0), (X1, Y0, Z0), (X1, Y0, Z1), (X0, Y0, Z1)],
            's': [(X0, Y0, Z1), (X1, Y0, Z1), (X1, Y1, Z1), (X0, Y1, Z1)], 'n': [(X1, Y0, Z0), (X0, Y0, Z0), (X0, Y1, Z0), (X1, Y1, Z0)],
            'e': [(X1, Y0, Z1), (X1, Y0, Z0), (X1, Y1, Z0), (X1, Y1, Z1)], 'w': [(X0, Y0, Z0), (X0, Y0, Z1), (X0, Y1, Z1), (X0, Y1, Z0)]}[f]
def box(X0, Y0, Z0, X1, Y1, Z1, uvs, faces=('top', 'bottom', 's', 'n', 'e', 'w'), aos=None):
    v = []
    for f in faces: v += quad(face_pts(X0, Y0, Z0, X1, Y1, Z1, f), uvs[f], NRM[f], aos[f] if aos else (1, 1, 1, 1))
    return v
def skin_box(u, v, w, h, d, x0, y0, z0, inflate=0.0):
    U = lambda a: a/ATL; V = lambda b: (192+b)/ATL; r = lambda a, b, c, dd: (U(a), V(b), U(a+c), V(b+dd))
    uvs = {'top': r(u+d, v, w, d), 'bottom': r(u+d+w, v, w, d), 'w': r(u, v+d, d, h), 's': r(u+d, v+d, w, h), 'e': r(u+d+w, v+d, d, h), 'n': r(u+2*d+w, v+d, w, h)}
    i = inflate; k = 1/16
    return box((x0-i)*k, (y0-i)*k, (z0-i)*k, (x0+w+i)*k, (y0+h+i)*k, (z0+d+i)*k, uvs)
def persp(fov, asp, n, f):
    t = 1/math.tan(math.radians(fov)/2); m = np.zeros((4, 4), 'f4')
    m[0, 0] = t/asp; m[1, 1] = t; m[2, 2] = (f+n)/(n-f); m[2, 3] = 2*f*n/(n-f); m[3, 2] = -1; return m
def ortho(l, r, b, t, n, f):
    m = np.eye(4, dtype='f4'); m[0, 0] = 2/(r-l); m[1, 1] = 2/(t-b); m[2, 2] = -2/(f-n); m[0, 3] = -(r+l)/(r-l); m[1, 3] = -(t+b)/(t-b); m[2, 3] = -(f+n)/(f-n); return m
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
    def __init__(self, W=1080, H=1080, SM=2048):
        self.W, self.H = W, H
        ctx = self.ctx = moderngl.create_standalone_context(backend='egl')
        self.ctex = ctx.texture((W, H), 4); self.dtex = ctx.depth_texture((W, H))
        self.fbo = ctx.framebuffer(color_attachments=[self.ctex], depth_attachment=self.dtex)
        self.stex = ctx.depth_texture((SM, SM)); self.stex.compare_func = ''; self.stex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.sfbo = ctx.framebuffer(depth_attachment=self.stex)
        img = Image.open('atlas.png').convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM)
        self.tex = ctx.texture((256, 256), 4, img.tobytes()); self.tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.prog = ctx.program(vertex_shader=VS, fragment_shader=FS); self.dprog = ctx.program(vertex_shader=DVS, fragment_shader=DFS)
        self.sky = ctx.program(vertex_shader=SVS, fragment_shader=SFS)
        q = np.array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1], 'f4')
        self.skyvao = ctx.vertex_array(self.sky, [(ctx.buffer(q.tobytes()), '2f', 'p')])
        self.meshes = {}
    def mesh(self, name, verts):
        a = np.array(verts, 'f4'); a[:, 4] = 1.0 - a[:, 4]; vbo = self.ctx.buffer(a.tobytes())
        self.meshes[name] = (self.ctx.vertex_array(self.prog, [(vbo, '3f 2f 3f 1f', 'in_pos', 'in_uv', 'in_n', 'in_ao')]),
                             self.ctx.vertex_array(self.dprog, [(vbo, '3f 2f 16x', 'in_pos', 'in_uv')]))
    def frame(self, cam, draws, env):
        ctx = self.ctx; ctx.disable(moderngl.CULL_FACE)
        sd = np.array(env['sundir'], 'f4'); sd /= np.linalg.norm(sd)
        c = np.array(env.get('shadow_center', cam['tgt']), 'f4'); R = env.get('shadow_r', 14)
        lvp = ortho(-R, R, -R, R, 1, 120) @ lookat(c + sd*60, c, (0, 1, 0) if abs(sd[1]) < 0.99 else (0, 0, 1))
        on = env.get('shadow', 1.0)
        if on:
            self.sfbo.use(); self.sfbo.clear(depth=1.0); ctx.enable(moderngl.DEPTH_TEST)
            self.dprog['lvp'].write(lvp.T.copy().tobytes()); self.tex.use(0); self.dprog['tex'].value = 0
            for name, M in draws:
                if name in ('clouds',): continue
                self.dprog['model'].write(M.T.copy().tobytes()); self.meshes[name][1].render()
        self.fbo.use(); self.fbo.clear(0, 0, 0, 1, depth=1.0)
        V = lookat(cam['eye'], cam['tgt']); P = persp(cam.get('fov', 60), self.W/self.H, 0.05, 400); vp = P @ V
        sp = vp @ np.array([*(np.array(cam['eye']) + sd*300), 1], 'f4'); sunp = (sp[0]/sp[3], sp[1]/sp[3]) if sp[3] > 0 else (5, 5)
        ctx.disable(moderngl.DEPTH_TEST)
        self.sky['top'].value = env['sky_top']; self.sky['hor'].value = env['sky_hor']; self.sky['sunp'].value = sunp
        self.sky['sunc'].value = env.get('sun_glow', (0, 0, 0)); self.sky['sunsz'].value = env.get('sun_size', 0.05); self.sky['stars'].value = env.get('stars', 0.0)
        self.skyvao.render(); ctx.enable(moderngl.DEPTH_TEST)
        pr = self.prog; pr['vp'].write(vp.T.copy().tobytes()); pr['lvp'].write(lvp.T.copy().tobytes())
        self.tex.use(0); pr['tex'].value = 0; self.stex.use(1); pr['shadow'].value = 1
        pr['sundir'].value = tuple(sd); pr['suncol'].value = env['suncol']; pr['amb'].value = env['amb']; pr['fogc'].value = env['sky_hor']
        pr['fogn'].value = env.get('fogn', 35.0); pr['fogf'].value = env.get('fogf', 95.0); pr['eyeglow'].value = env.get('eyeglow', 0.0); pr['shadow_on'].value = on
        for name, M in draws:
            pr['emis'].value = 0.9 if name == 'clouds' else 0.0
            pr['model'].write(M.T.copy().tobytes()); self.meshes[name][0].render()
        rgb = np.frombuffer(self.ctex.read(), np.uint8).reshape(self.H, self.W, 4)[::-1, :, :3]
        dep = np.frombuffer(self.dtex.read(), np.float32).reshape(self.H, self.W)[::-1]
        n, f = 0.05, 400.0; z = 2*n*f/(f+n-(2*dep-1)*(f-n))
        return rgb.copy(), z, sunp
