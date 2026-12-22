import bpy,math,random,numpy as np
from mathutils import Vector,Matrix,Euler
V=Vector
FOG=[(0,0,0),0.0]
MC={}
def reset(sky=(0,0,0),sky2=None,stren=1.0,fog=(0,0,0),fd=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); MC.clear(); FOG[0]=fog;FOG[1]=fd
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'
    c.samples=20; c.use_adaptive_sampling=True; c.adaptive_threshold=0.05
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=1; c.transparent_max_bounces=4
    c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False
    s.view_settings.view_transform='Standard'; s.render.resolution_x=s.render.resolution_y=1080
    s.render.threads_mode='FIXED'; s.render.threads=2
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; n=nt.nodes; n.clear()
    o=n.new('ShaderNodeOutputWorld'); b=n.new('ShaderNodeBackground'); b.inputs[1].default_value=stren; nt.links.new(b.outputs[0],o.inputs[0])
    if sky2 is None: b.inputs[0].default_value=(*sky,1)
    else:
        tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); r=n.new('ShaderNodeValToRGB')
        nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs[0])
        r.color_ramp.elements[0].color=(*sky,1); r.color_ramp.elements[0].position=0.0
        r.color_ramp.elements[1].color=(*sky2,1); r.color_ramp.elements[1].position=0.55
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera=cam; cam.data.clip_end=500
    return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mat(name,col=None,rough=.7,metal=0.,var=.18,px=8,emit=None,es=0,attr=False,coord='Object',spec=.3):
    k=(name,)
    if k in MC: return MC[k]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; n.clear(); L=nt.links.new
    out=n.new('ShaderNodeOutputMaterial')
    if emit:
        e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*emit,1); e.inputs[1].default_value=es; L(e.outputs[0],out.inputs[0]); MC[k]=m; return m
    p=n.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Specular IOR Level'].default_value=spec
    tc=n.new('ShaderNodeTexCoord'); g=n.new('ShaderNodeNewGeometry')
    a=n.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; L(tc.outputs[coord],a.inputs[0]); a.inputs[1].default_value=(px,)*3; a.inputs[2].default_value=(.013,.017,.011)
    # nudge inside surface so floor() is stable
    f=n.new('ShaderNodeVectorMath'); f.operation='FLOOR'; L(a.outputs[0],f.inputs[0])
    w=n.new('ShaderNodeTexWhiteNoise'); L(f.outputs[0],w.inputs[0])
    mr=n.new('ShaderNodeMapRange'); L(w.outputs['Value'],mr.inputs[0]); mr.inputs[3].default_value=1-var; mr.inputs[4].default_value=1+var
    mx=n.new('ShaderNodeVectorMath'); mx.operation='SCALE'
    if attr: at=n.new('ShaderNodeVertexColor'); at.layer_name='Col'; L(at.outputs[0],mx.inputs[0])
    else: mx.inputs[0].default_value=col
    L(mr.outputs[0],mx.inputs['Scale']); L(mx.outputs[0],p.inputs['Base Color'])
    last=p
    if FOG[1]>0:
        cd=n.new('ShaderNodeCameraData'); ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY'; L(cd.outputs['View Distance'],ma.inputs[0]); ma.inputs[1].default_value=-FOG[1]
        ex=n.new('ShaderNodeMath'); ex.operation='EXPONENT'; L(ma.outputs[0],ex.inputs[0])
        e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*FOG[0],1); ms=n.new('ShaderNodeMixShader'); L(ex.outputs[0],ms.inputs[0]); L(e.outputs[0],ms.inputs[1]); L(p.outputs[0],ms.inputs[2]); last=ms
    L(last.outputs[0],out.inputs[0]); MC[k]=m; return m
CF=[((0,3,2,1)),((4,5,6,7)),((0,1,5,4)),((1,2,6,5)),((2,3,7,6)),((3,0,4,7))]
CV=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)])*.5
def mesh(name,vs,fs,cols,m):
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); 
    if cols is not None:
        ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); arr=np.ones((len(fs)*4,4),np.float32); arr[:,:3]=np.repeat(np.array(cols,np.float32),4,0); ca.data.foreach_set('color',arr.ravel())
    me.materials.append(m); return link(bpy.data.objects.new(name,me))
def cubes(name,L,m=None):
    """L: (x,y,z,sx,sy,sz,(r,g,b))"""
    vs=[];fs=[];cs=[]
    for x,y,z,sx,sy,sz,c in L:
        b=len(vs); vs+= (CV*(sx,sy,sz)+(x,y,z)).tolist(); fs+=[tuple(b+i for i in f) for f in CF]; cs+=[c]*6
    return mesh(name,vs,fs,cs,m or mat('block',attr=True,px=8,var=.16,rough=.85))
def terrain(h,colf,x0,y0,m=None):
    nx,ny=h.shape; vs=[];fs=[];cs=[]
    def q(a,c): b=len(vs); vs.extend(a); fs.append((b,b+1,b+2,b+3)); cs.append(c)
    R=random.Random(3)
    for i in range(nx):
        for j in range(ny):
            z=h[i,j]; x=x0+i;y=y0+j; k=R.uniform(.88,1.12); top,side=colf(i,j,z,R); top=[t*k for t in top]
            q([(x,y,z),(x+1,y,z),(x+1,y+1,z),(x,y+1,z)],top)
            for di,dj,a in((1,0,((x+1,y),(x+1,y+1))),(-1,0,((x,y+1),(x,y))),(0,1,((x+1,y+1),(x,y+1))),(0,-1,((x,y),(x+1,y)))):
                I,J=i+di,j+dj; zz=h[I,J] if 0<=I<nx and 0<=J<ny else z-6
                t=z
                while t>zz+1e-6:
                    b=max(zz,t-1); k2=R.uniform(.85,1.1); c=[s*k2 for s in (side if t<z or True else top)]
                    q([(*a[0],b),(*a[1],b),(*a[1],t),(*a[0],t)],c); t=b
    return mesh('terr',vs,fs,cs,m or mat('block',attr=True,px=8,var=.16,rough=.85))
def light(kind,loc,e,col=(1,1,1),size=1,to=None):
    d=bpy.data.lights.new('l',kind); d.energy=e; d.color=col
    if kind=='SUN': d.angle=.02
    elif kind=='AREA': d.size=size
    else: d.shadow_soft_size=size*.3
    o=link(bpy.data.objects.new('l',d)); o.location=loc
    if to is not None: o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def cam(target,dist,az,el,lens=35,roll=0):
    c=bpy.context.scene.camera; a,e=math.radians(az),math.radians(el); t=V(target)
    p=t+V((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist
    c.location=p; c.rotation_euler=((t-p).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(math.radians(roll),3,'Z')).to_euler(); c.data.lens=lens
PAL={'new':dict(body=(.028,.030,.042),trim=(.085,.09,.12),acc=(.75,.16,.03),glow=(1.,.33,.06),cape=(.55,.075,.02)),
     'old':dict(body=(.20,.23,.27),trim=(.36,.40,.45),acc=(.10,.25,.40),glow=(.25,.65,1.),cape=(.08,.15,.28))}
class Bot:
    def __init__(s,kind='new',loc=(0,0,0),rot=0,sword=True,glow=2.3,name=None,simple=False):
        P=PAL[kind]; K=kind; s.kind=kind
        B=mat(K+'body',P['body'],.38,.55,.35,px=16); T=mat(K+'trim',P['trim'],.32,.75,.25,px=16); A=mat(K+'acc',P['acc'],.55,.1,.2,px=16); C=mat(K+'cape',P['cape'],.9,0,.25,px=12); G=mat(K+'glow%g'%glow,emit=P['glow'],es=glow)
        E=lambda n,p,par: s._e(n,p,par)
        s.root=E('root',loc,None); s.root.rotation_euler[2]=math.radians(rot)
        s.hip=E('hip',(0,0,.85),s.root); s.chest=E('chest',(0,0,.05),s.hip); s.head=E('head',(0,0,.80),s.chest)
        s.aL=E('aL',(.40,0,.66),s.chest); s.aR=E('aR',(-.40,0,.66),s.chest); s.fL=E('fL',(.03,0,-.36),s.aL); s.fR=E('fR',(-.03,0,-.36),s.aR)
        s.lL=E('lL',(.15,0,0),s.hip); s.lR=E('lR',(-.15,0,0),s.hip); s.kL=E('kL',(0,0,-.42),s.lL); s.kR=E('kR',(0,0,-.42),s.lR); s.cape=E('cape',(0,.20,.74),s.chest)
        b=s.box
        b(s.chest,(0,0,.42),(.60,.32,.66),B); b(s.chest,(0,-.165,.52),(.46,.05,.34),T); b(s.chest,(0,-.20,.52),(.15,.03,.15),G); b(s.chest,(0,0,.06),(.46,.28,.14),T); b(s.chest,(0,-.15,.06),(.12,.03,.08),A)
        b(s.head,(0,0,.25),(.54,.50,.46),B); b(s.head,(0,-.255,.22),(.46,.03,.26),T if 0 else mat(K+'visor',(.004,.004,.006),.15,.2,0))
        b(s.head,(-.12,-.275,.25),(.13,.02,.075),G); b(s.head,(.12,-.275,.25),(.13,.02,.075),G); b(s.head,(0,-.26,.445),(.56,.04,.09),A)
        b(s.head,(.30,0,.28),(.07,.22,.22),T); b(s.head,(-.30,0,.28),(.07,.22,.22),T)
        if kind=='new':
            for sx in(1,-1):
                b(s.head,(sx*.30,.04,.56),(.06,.14,.40),A); b(s.head,(sx*.30,.10,.80),(.06,.10,.16),A); b(s.head,(sx*.30,-.04,.40),(.065,.03,.12),G)
            b(s.head,(0,.02,.54),(.08,.40,.14),A)
        else: b(s.head,(.18,.05,.58),(.04,.04,.22),T); b(s.head,(.18,.05,.71),(.08,.08,.08),G)
        for sx,a,f in((1,s.aL,s.fL),(-1,s.aR,s.fR)):
            b(a,(sx*.03,0,-.15),(.20,.22,.42),B); b(a,(sx*.05,0,.06),(.32,.36,.18),T); b(a,(sx*.05,0,.16),(.24,.28,.06),A)
            b(f,(0,0,-.16),(.24,.26,.32),T); b(f,(0,-.0,-.04),(.25,.27,.03),G); b(f,(0,0,-.36),(.17,.19,.12),B)
        for l,k in((s.lL,s.kL),(s.lR,s.kR)):
            b(l,(0,0,-.20),(.23,.25,.44),B); b(k,(0,0,-.17),(.27,.30,.36),T); b(k,(0,-.05,-.37),(.28,.40,.12),B); b(k,(0,-.155,-.12),(.10,.02,.16),G)
        if kind=='new':
            s.cs=[]; par=s.cape
            for i in range(5):
                e=E('c%d'%i,(0,0,-.24 if i else 0),par); b(e,(0,.02,-.12),(.62+.05*i,.05,.25),C); s.cs.append(e); par=e
            b(s.cs[-1],(0,.02,-.235),(.84,.055,.03),G)
        s.sw=None
        if sword:
            s.sw=E('sw',(0,-.06,-.37),s.fR); b(s.sw,(0,0,0),(.07,.26,.07),A); b(s.sw,(0,-.16,0),(.09,.07,.34),T)
            for i in range(9): b(s.sw,(0,-.26-.14*i,0),(.045,.15,.16 if i<8 else .08),G)
        s.pose()
    def _e(s,n,p,par):
        o=link(bpy.data.objects.new(n,None)); o.location=p; o.parent=par; return o
    def box(s,par,p,sz,m):
        me=bpy.data.meshes.new('b'); me.from_pydata((CV*np.array(sz)).tolist(),[],[tuple(f) for f in CF]); me.materials.append(m); o=link(bpy.data.objects.new('b',me)); o.location=p; o.parent=par
        if min(sz)>.06: bv=o.modifiers.new('b','BEVEL'); bv.width=.010; bv.segments=1
        return o
    def pose(s,**k):
        d=dict(head=(0,0,0),chest=(0,0,0),aL=(0,8,0),aR=(0,-8,0),fL=(18,0,0),fR=(18,0,0),lL=(0,3,0),lR=(0,-3,0),kL=(0,0,0),kR=(0,0,0),sw=(0,0,0),cape=8,wave=0,hip=0); d.update(k)
        for n in('head','chest','aL','aR','fL','fR','lL','lR','kL','kR','sw'):
            o=getattr(s,n)
            if o: o.rotation_euler=[math.radians(-d[n][0]) if n[0] in'afs' and n!='sw' else math.radians(d[n][0]),math.radians(-d[n][1]),math.radians(d[n][2])]
        s.hip.location[2]=.85+d['hip']
        if s.kind=='new':
            for i,c in enumerate(s.cs): c.rotation_euler[0]=math.radians(d['cape']*(.12 if i else .8)+7*math.sin(d['wave']-i*.9))
def tag(txt,loc,size=.2,col=(1,1,1)):
    c=bpy.data.curves.new('t','FONT'); c.body=txt; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.font=bpy.data.fonts.load(FONT)
    c.materials.append(mat('txt',emit=col,es=1.0)); o=link(bpy.data.objects.new('t',c)); o.location=loc
    w=len(txt)*size*.62+.12; me=bpy.data.meshes.new('p'); me.from_pydata([(-w/2,-size*.62,-.01),(w/2,-size*.62,-.01),(w/2,size*.62,-.01),(-w/2,size*.62,-.01)],[],[(0,1,2,3)])
    m=bpy.data.materials.new('plate'); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); a=n.new('ShaderNodeOutputMaterial'); t=n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.35,.35,.35,1); m.node_tree.links.new(t.outputs[0],a.inputs[0]); me.materials.append(m)
    p=link(bpy.data.objects.new('p',me)); p.parent=o; o['tag']=1
    for q in(o,p): q.visible_diffuse=False;q.visible_glossy=False;q.visible_shadow=False
    return o
def facetags():
    r=bpy.context.scene.camera.rotation_euler
    for o in bpy.data.objects:
        if o.get('tag'): o.rotation_euler=r
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
