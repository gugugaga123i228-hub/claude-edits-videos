import sys,os,time;sys.path.insert(0,'/home/claude/op')
from lib import *
R=random.Random(7)
def nz(nx,ny,sc,amp,seed=1,oct=2):
    rs=np.random.RandomState(seed); import cv2; h=np.zeros((nx,ny),np.float32)
    for o in range(oct):
        k=rs.rand(max(3,int(nx/sc*2**o)+2),max(3,int(ny/sc*2**o)+2)).astype(np.float32); h+=cv2.resize(k,(ny,nx),interpolation=cv2.INTER_CUBIC)*amp/2**o
    return h
def flat(h,x0,y0,r=5,cx=0,cy=0,lvl=0):
    for i in range(h.shape[0]):
        for j in range(h.shape[1]):
            d=math.hypot(x0+i+.5-cx,y0+j+.5-cy); w=min(1,max(0,(d-r)/6)); h[i,j]=lvl*(1-w)+h[i,j]*w
    return np.round(h)
def tree(x,y,z,L,leaf=(.05,.16,.03),h=4):
    for k in range(h): L.append((x,y,z+k+.5,1,1,1,(.10,.055,.025)))
    for a in range(-2,3):
        for b in range(-2,3):
            for c in range(3):
                if abs(a)+abs(b)+c<5 and R.random()<.93: k=R.uniform(.8,1.2); L.append((x+a,y+b,z+h+c-.5,1,1,1,tuple(k*t for t in leaf)))
sm=lambda u:u*u*(3-2*u)
eo=lambda u,p=2.4:1-(1-min(1,max(0,u)))**p
def path(a,b,u): return [x+(y-x)*u for x,y in zip(a,b)]
def rim(col=(1,.42,.12),e=500,k=200): light('AREA',(-3,-4,4),k,(1,.88,.75),2,(0,0,1)); light('AREA',(3,3,3),e,col,2,(0,0,1.2)); light('AREA',(-3,3,2),e*.5,col,2,(0,0,1.2)); light('AREA',(3.5,-2,1.5),90,(.35,.5,1),2,(0,0,1))
def desert():
    reset((.95,.30,.07),(.10,.10,.30),.75,fog=(.85,.28,.10),fd=.006)
    h=nz(70,70,14,4.2,5); h=flat(h-1.6,-35,-30,9); terrain(h,lambda i,j,z,r:((.62,.40,.18),(.50,.30,.13)),-35,-30)
    L=[]
    for x,y in((-9,9),(8,12),(12,5),(-13,3),(4,17),(-6,15)):
        z=h[x+35,y+30]
        for k in range(3): L.append((x+.5,y+.5,z+k+.5,.8,.8,1,(.06,.20,.05)))
    cubes('cact',L); o=cubes('sun',[(6,38,8,9,.5,9,(1,1,1))],mat('sun',emit=(1.,.75,.35),es=1.6)); 
    light('SUN',(0,0,0),3.2,(1,.55,.25),1).rotation_euler=(math.radians(-68),0,math.radians(-12)); light('AREA',(-4,-6,5),420,(1,.75,.6),4,(0,0,1)); return h
def meadow():
    reset((.50,.72,1.),(.10,.28,.85),.9,fog=(.5,.7,.95),fd=.008)
    h=nz(70,70,12,3.2,9); h=flat(h-1.3,-35,-30,9); terrain(h,lambda i,j,z,r:((.12,.32,.05),(.16,.09,.045)),-35,-30)
    L=[]
    for x,y in((-8,6),(9,10),(-14,14),(3,19),(15,16),(-4,25),(12,-3)): tree(x+.5,y+.5,h[x+35,y+30],L,h=4+abs(x)%2)
    for _ in range(140):
        x,y=R.randint(-14,14),R.randint(-4,20); 
        if math.hypot(x,y)<1.5: continue
        z=h[x+35,y+30]; c=R.choice([(.9,.15,.05),(.95,.75,.1),(.9,.9,.95),(.45,.2,.8)]); L+=[(x+.5,y+.5,z+.2,.08,.08,.4,(.08,.3,.04)),(x+.5,y+.5,z+.48,.28,.28,.2,c)]
    cubes('tr',L); C=[]
    for _ in range(14):
        x,y=R.randint(-45,45),R.randint(25,75); C.append((x,y,22,R.randint(6,14),R.randint(5,9),1.5,(1,1,1)))
    cubes('cl',C,mat('cl',emit=(1,1,1),es=.95)); s=light('SUN',(0,0,0),4,(1,.93,.8)); s.rotation_euler=(math.radians(48),0,math.radians(-35))
def snow():
    reset((.02,.07,.13),(.004,.008,.035),1.0,fog=(.02,.06,.12),fd=.014)
    h=nz(70,70,11,4.5,4); h=flat(h-1.4,-35,-30,8); terrain(h,lambda i,j,z,r:((.62,.72,.85),(.20,.22,.28)),-35,-30)
    L=[]
    for x,y in((-7,8),(8,9),(-13,12),(3,16),(14,14),(-4,20),(9,20)): tree(x+.5,y+.5,h[x+35,y+30],L,(.30,.42,.50),4)
    cubes('tr',L)
    for k,(c,y) in enumerate((((.05,.9,.45),46),((.1,.5,1.),54),((.5,.2,1.),60))):
        A=[(x*1.5,y+5*math.sin(x*.22+k),21+k*3+2.5*math.sin(x*.35+k*2),1.5,.3,5+3*abs(math.sin(x*.5+k)),(1,1,1)) for x in range(-34,35)]
        cubes('au%d'%k,A,mat('au%d'%k,emit=c,es=.55))
    f=[(R.uniform(-9,9),R.uniform(-5,14),R.uniform(0,8),.05,.05,.05,(1,1,1)) for _ in range(320)]
    o=cubes('fl',f,mat('fl',emit=(.8,.9,1),es=.9)); light('AREA',(-4,-5,6),420,(.5,.7,1),3,(0,0,1)); light('AREA',(4,5,5),600,(.1,1,.6),3,(0,0,1)); return o
def lava():
    reset((.10,.012,.004),(.02,.003,.002),1,fog=(.28,.04,.01),fd=.012)
    h=nz(60,60,8,8,12); h=flat(h-4.5,-30,-25,5); terrain(h,lambda i,j,z,r:((.12,.035,.03),(.09,.022,.02)),-30,-25)
    cubes('lv',[(0,5,-1.2,80,80,.2,(1,1,1))],mat('lv',px=1,emit=(1.,.20,.02),es=2.2)); L=[]
    for x,y in((-6,11),(7,13),(0,20),(13,9)): L+=[(x,y,8,1.4,.4,20,(1,1,1)),(x+1,y,8,.8,.4,20,(1,1,1))]
    cubes('lf',L,mat('lv')); E=[(R.uniform(-7,7),R.uniform(-4,10),R.uniform(0,7),.06,.06,.06,(1,1,1)) for _ in range(170)]
    o=cubes('em',E,mat('emb',emit=(1,.4,.06),es=2.5)); rim((1,.3,.05),600,170); return o
def hall():
    reset((.012,.013,.02),None,1,fog=(.05,.035,.03),fd=.02); L=[]
    g=lambda:(lambda k:(.17*k,.17*k,.19*k))(R.uniform(.65,1.25))
    for x in range(-7,8):
        for y in range(-8,17): L.append((x,y,-.5,1,1,1,g()))
    for x in range(-7,8):
        for z in range(0,10): L.append((x,16,z+.5,1,1,1,g()))
    for y in range(-6,17,1):
        for z in range(0,10): L+=[(-7.5,y,z+.5,1,1,1,g()),(7.5,y,z+.5,1,1,1,g())]
    for y in range(-2,16,4):
        for x in(-5,5):
            for z in range(0,9): L.append((x,y,z+.5,1.3,1.3,1,g()))
    for y in range(-6,17): L.append((0,y,.02,2.4,1,.06,(.42,.05,.02)))
    cubes('hl',L); T=[]
    for y in range(-2,16,4):
        for x in(-4.1,4.1): T.append((x,y,3.2,.25,.25,.4,(1,1,1))); light('POINT',(x*.93,y,3.4),75,(1,.45,.13),.6)
    cubes('to',T,mat('to',emit=(1,.5,.12),es=3)); cubes('bn',[(x,15.4,5.5,1.6,.1,5,(1,1,1)) for x in(-3.2,3.2)],mat('bn',emit=(1,.2,.03),es=.7))
    light('AREA',(-2,-5,4),200,(1,.8,.65),2,(0,0,1)); light('AREA',(2,4,4),350,(1,.45,.15),2,(0,0,1))
def code():
    reset((0,.004,.008),None,1); G=[]
    cubes('fl',[(0,8,-.05,60,60,.1,(.01,.013,.02))],mat('gl',attr=True,rough=.12,metal=.6,var=.02)); L={0:[],1:[],2:[],3:[]}
    for wx,wy,rot in((-6.2,0,1),(6.2,0,1),(0,13,0)):
        for r in range(26):
            p=-9+R.randint(0,3)*.8; 
            while p<9:
                w=R.choice([.4,.7,1.1,1.6,2.2]); 
                if p+w>9.5 or R.random()<.14: break
                z=.3+r*.36; q=p+w/2; k=R.choice([0,0,1,2,3]); L[k].append((wx,wy+q+4,z,.05,w,.17,(1,1,1)) if rot else (wx+q*.66,wy,z,w*.66,.05,.17,(1,1,1))); p+=w+.2
    for k,c in enumerate(((.08,.9,.55),(1,.36,.07),(.25,.55,1),(.75,.8,.85))): cubes('c%d'%k,L[k],mat('c%d'%k,emit=c,es=1.5))
    rim((.1,.9,.6),300,170)
def city():
    reset((.05,.02,.10),(.004,.004,.02),1,fog=(.07,.025,.12),fd=.009); L=[];W={0:[],1:[],2:[]}
    for i in range(-8,9):
        for j in range(1,15):
            x,y=i*6+R.uniform(-1,1),j*6+3; h=R.uniform(6,24); s=R.uniform(3.4,4.6); L.append((x,y,h/2-20,s,s,h,(.02,.022,.035)))
            for z in np.arange(1,h-1,1.1):
                for q in np.arange(-s/2+.5,s/2-.3,.8):
                    if R.random()<.42: W[R.choice([0,0,1,2])].append((x+q,y-s/2-.02,z-20,.42,.04,.5,(1,1,1)))
    L.append((0,1.5,-10.5,7,7,21-.0,(.045,.045,.06))); L+=[(x,-1.9,.15,.7,.3,.3,(.09,.09,.12)) for x in np.arange(-3,3.4,.85)]
    cubes('b',L); [cubes('w%d'%k,W[k],mat('w%d'%k,emit=c,es=1.4)) for k,c in enumerate(((1,.55,.2),(.2,.6,1),(1,.12,.5)))]
    rim((1,.15,.55),550,200)
def studio(rc=(1,.36,.08),e=600): reset(); rim(rc,e,170)
def arena():
    reset((.02,.03,.07),None,1); L=[];G=[]
    for x in range(-14,15):
        for y in range(-14,15):
            d=math.hypot(x,y); k=R.uniform(.75,1.2); r=int(d)%4
            if r==3 and d<14: G.append((x,y,-.5,1,1,1,(1,1,1)))
            else: L.append((x,y,-.5+(1.0 if d>13 else 0),1,1,1,(.09*k,.10*k,.14*k)))
    cubes('a',L); cubes('g',G,mat('ag',emit=(1,.30,.05),es=1.3)); light('AREA',(-4,-4,9),1500,(.7,.8,1),4,(0,0,0))
def burst(n,col,c0,seed=1,smin=.05,smax=.22):
    rr=random.Random(seed); P=[]
    m=mat('bu%s'%str(col),emit=col,es=2.2)
    for i in range(n):
        a=rr.uniform(0,6.28);e=rr.uniform(-.2,1.4);v=rr.uniform(2,9); s=rr.uniform(smin,smax); o=cubes('q',[(0,0,0,s,s,s,(1,1,1))],m); o.rotation_euler=(a,e,a); P.append((o,V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*v))
    def f(t):
        for o,v in P:
            if t<0: o.location=(0,0,-99); continue
            d=(1-math.exp(-3*t))/3; p=V(c0)+v*d*2; p.z=max(.05,p.z-3*t*t); o.location=p; k=max(0.001,1-t/1.6); o.scale=(k,)*3
    return f
S={}
def shot(n):
    def d(f): S[f.__name__]=(f,n); return f
    return d
# u = 0..1 inside shot, t = seconds
@shot(87)
def s01():
    desert(); o=Bot('old',(0,0,0),12,sword=False); n=Bot('new',(0,0,0),-6); tg=tag('Opus 5.5',(0,0,2.45),.2); tn=tag('Opus 5.6',(0,0,2.75),.22,(1,.75,.4)); b=burst(110,(.3,.7,1),(0,0,1),2)
    H=.98
    def a(u,t):
        o.pose(head=(3*math.sin(t*3),0,10*math.sin(t*2)),aL=(4*math.sin(t*3),8,0))
        k=t-H; vis=t>=H; o.root.location=(0,0,0) if not vis else (0,0,-60); tg.location=(0,0,2.45) if not vis else (0,0,-60); b(k)
        fall=max(0,(H+.02-t)/.22); z=fall*16 if t>H-.24 else 90; n.root.location=(0,0,max(0,z)); 
        c=math.exp(-max(0,k)*4.5) if vis else 1
        n.pose(hip=-.26*c,lL=(-55*c,4,0),kL=(75*c,0,0),lR=(20*c,-4,0),kR=(35*c,0,0),chest=(26*c,0,0),head=(-10*c,0,-8*eo(k/1.5)),aL=(-25*c,14+30*c,0),aR=(-15*c+14*eo(k),-10-28*c,0),fR=(25,0,0),sw=(5,0,0),cape=8+80*c,wave=t*5)
        tn.location=(0,0,2.75) if k>.25 else (0,0,-60)
        q=eo(t/2.9,1.6); cam((0,0,1.3),7.4-1.6*q,-24+30*q,5,40)
    return a
@shot(39)
def s02():
    meadow(); L=[]
    for r in range(5):
        for c in range(-6,7): x=Bot('old',(c*1.25+(r%2)*.6,3.2+r*1.7,0),R.uniform(-6,6),sword=False); x.pose(head=(R.uniform(-4,4),0,R.uniform(-15,15)))
    n=Bot('new',(0,0,0),0); tag('Opus 5.6',(0,0,2.75),.22,(1,.75,.4))
    def a(u,t): n.pose(aR=(10,-14,0),fR=(20,0,0),sw=(-10,0,0),cape=18,wave=t*6); q=eo(u,1.5); cam((-1.6+1.6*q,.6,1.35),8.6-3.0*q,-32+26*q,6,34)
    return a
@shot(29)
def s03():
    studio(); n=Bot()
    def a(u,t): n.pose(head=(8-10*sm(u),0,0),aR=(8,-12,0),cape=10,wave=t*3); cam((0,0,1.0+.55*sm(u)),6-2.9*sm(u),0,0,50)
    return a
@shot(14)
def s05():
    studio(); n=Bot('new',(-1.2,0,0),0); o=Bot('old',(1.6,1.6,0),0,sword=False)
    def a(u,t): n.pose(aR=(20*u,-12,0),cape=10); n.root.scale=(1+.5*eo(u),)*3; o.pose(head=(10*u,0,0)); o.root.scale=(1-.45*eo(u),)*3; cam((.05,0,1.35),8.2,0,3,45)
    return a
@shot(12)
def d01():
    hall(); n=Bot(); tag('Opus 5.6',(0,0,2.75),.22,(1,.75,.4))
    def a(u,t): q=eo(u); n.pose(aR=(10+10*q,-22,0),fR=(18,0,0),sw=(-25,0,0),cape=14,wave=t*8); cam((0,0,1.45),5.8-1.2*q,14-10*q,0,34)
    return a
@shot(12)
def d02():
    meadow(); n=Bot('new',(0,0,0),0)
    def a(u,t): q=eo(u); n.pose(head=(-4,0,-18),aR=(60,-10,0),fR=(20,0,0),sw=(-40,0,0),cape=45,wave=t*14); cam((0,0,1.35),4.3-.5*q,-62+22*q,-6,32)
    return a
@shot(12)
def d03():
    code(); n=Bot(); 
    def a(u,t): q=eo(u); n.pose(aL=(62,16,0),aR=(62,-16,0),fL=(28,0,0),fR=(28,0,0),sw=(-60,0,0),head=(6,0,0),cape=12,wave=t*8); cam((0,0,1.3),7-1.6*q,-20+16*q,6,30)
    return a
@shot(12)
def d04():
    studio((.25,.5,1),700); n=Bot(); 
    def a(u,t): q=eo(u); n.pose(aR=(150,-14,0),fR=(10,0,0),sw=(75,0,0),aL=(10,20,0),cape=30,wave=t*10); n.root.rotation_euler[2]=math.radians(-150+165*q); cam((0,0,1.55),5.4,0,2,42)
    return a
@shot(12)
def d05():
    f=snow(); n=Bot(); 
    def a(u,t): q=eo(u); f.location.z=-t*2; n.pose(head=(-10,0,14),aR=(12,-16,0),cape=40,wave=t*12); cam((0,0,1.7),4.6-.6*q,30-20*q,-9,28)
    return a
@shot(12)
def d06():
    h=lava(); n=Bot(); 
    def a(u,t): q=eo(u); h.location.z=t*2.5; w=t*14; n.pose(lL=(-32*math.cos(w),2,0),lR=(32*math.cos(w),-2,0),kL=(20,0,0),kR=(20,0,0),aL=(28*math.cos(w),10,0),aR=(-18*math.cos(w)+15,-12,0),chest=(8,0,0),cape=38,wave=w); n.root.location=(0,1.0-1.5*u,0); cam((0,-.3,1.25),6.2-1.8*q,-10,3,36)
    return a
@shot(12)
def d07():
    desert(); n=Bot('new',(-1.5,0,0),72); o=Bot('old',(1.9,0,0),-72,sword=False); 
    def a(u,t): q=eo(u); n.pose(aR=(85,-6,0),fR=(5,0,0),sw=(-78,0,0),chest=(6,0,0),lL=(-22,3,0),lR=(20,-3,0),cape=34,wave=t*11); o.pose(aL=(60*q,10,0),aR=(60*q,-10,0),fL=(60,0,0),fR=(60,0,0),chest=(-10*q,0,0),head=(-8*q,0,0)); cam((.1,0,1.25),7.2-.9*q,-6+10*q,1,36)
    return a
@shot(12)
def d08():
    desert(); n=Bot('new',(-.4,0,0),60); o=Bot('old',(1.35,.1,0),-70,sword=False); b=burst(110,(.3,.7,1),(1.2,0,1.2),5)
    def a(u,t): 
        k=t-.13; q=eo(t/.16,1.5); n.pose(aR=(150-125*q,-10+30*q,0),fR=(10,0,0),sw=(20-60*q,0,0),chest=(-8+22*q,0,0),lL=(-30*q,3,0),lR=(28*q,-3,0),cape=30+30*q,wave=t*12); o.pose(chest=(-14*q,0,0)); 
        if k>0: o.root.location=(0,0,-60)
        b(k); cam((.4,0,1.25),5.6-.5*q,6-12*eo(u),0,36)
    return a
@shot(12)
def d09():
    city(); n=Bot(); 
    def a(u,t): q=eo(u); n.pose(head=(0,0,20),aR=(8,-14,0),cape=52,wave=t*12); n.root.rotation_euler[2]=math.radians(150); cam((0,1.0,1.7),7.6-1.4*q,-16+14*q,9,28)
    return a
@shot(12)
def d10():
    studio(); n=Bot(); 
    def a(u,t): q=eo(u); n.pose(aR=(70,30,0),fR=(55,0,0),sw=(35,0,0),aL=(55,-25,0),fL=(65,0,0),head=(5,0,0),cape=10); cam((0,0,1.62),3.0-.7*q,-8+8*q,0,50)
    return a
@shot(13)
def d11():
    arena(); n=Bot('new',(0,0,0),0); 
    def a(u,t): q=eo(u); n.pose(aR=(10,-70,0),fR=(5,0,0),sw=(-85,0,0),aL=(10,50,0),cape=70,wave=t*8); n.root.rotation_euler[2]=math.radians(-40+80*q); cam((0,0,.8),13.5-7*q,20-50*q,52,34)
    return a
@shot(12)
def d12():
    arena(); n=Bot('new',(0,0,0),0); b=burst(150,(1,.35,.06),(0,0,.6),8)
    def a(u,t): q=eo(u); n.pose(aR=(40,-78,0),fR=(0,0,0),sw=(-85,0,0),aL=(30,60,0),chest=(14,0,0),lL=(-20,8,0),lR=(20,-8,0),cape=80,wave=t*10); n.root.rotation_euler[2]=math.radians(-300*(1-q)+20); b(t*1.1+.03); cam((0,0,1.0),6.6-1.2*q,-14,16,32)
    return a
@shot(12)
def d13():
    reset((.004,.008,.02),None,1); rim((.2,.6,1),500,190); n=Bot('new',(0,-.5,0),0,sword=False); m=mat('ho',emit=(.15,.6,1),es=1.4); O=[]
    def gear(r,teeth,loc):
        L=[]; N=teeth*2
        for i in range(N*2):
            a=i/(N*2)*6.283; L.append((math.cos(a)*r,0,math.sin(a)*r,.07,.10,.07,(1,1,1)))
            if (i//2)%2==0: L.append((math.cos(a)*(r+.11),0,math.sin(a)*(r+.11),.07,.10,.07,(1,1,1)))
        for i in range(12): 
            for s in(.25,.5,.75): a=i//2/6*6.283; L.append((math.cos(a)*r*s,0,math.sin(a)*r*s,.05,.05,.05,(1,1,1)))
        o=cubes('g',L,m); o.location=loc; O.append(o)
    gear(.72,12,(0,-.1,1.35)); gear(.42,7,(1.25,.0,1.75)); gear(.5,8,(-1.3,.0,1.05)); gear(.3,5,(-1.0,0,2.15))
    def a(u,t): 
        q=eo(u)
        for i,o in enumerate(O): o.rotation_euler[1]=(1 if i%2 else -1)*(q*1.6+t)*(1,1.7,1.4,2.2)[i]
        n.pose(aL=(72,26,0),aR=(72,-26,0),fL=(20,0,0),fR=(20,0,0),head=(4,0,0),cape=10); cam((0,0,1.5),6.4-1.3*q,-24+20*q,3,40)
    return a
@shot(13)
def d14():
    hall(); n=Bot('new',(0,7,1.0),0); g=(.035,.035,.045); cubes('th',[(0,7.5,.5,3.4,3,1,g),(0,6.1,.25,4.4,1.2,.5,g),(0,7.35,1.35,1.1,.9,.7,g),(0,7.95,2.3,1.3,.25,3.0,g),(-.62,7.3,1.85,.18,1,.4,(.7,.15,.03)),(.62,7.3,1.85,.18,1,.4,(.7,.15,.03))])
    for i in range(4):
        for sx in(1,-1): x=Bot('old',(sx*(1.9+.2*(i%2)),4.8-i*1.7,0),0,sword=False); x.root.rotation_euler[2]=math.radians(180+sx*22); x.pose(hip=-.42,lL=(-80,0,0),kL=(85,0,0),lR=(0,0,0),kR=(88,0,0),head=(24,0,0),chest=(12,0,0))
    def a(u,t): q=eo(u); n.pose(hip=.0,lL=(-82,8,0),lR=(-82,-8,0),kL=(82,0,0),kR=(82,0,0),aL=(34,14,0),fL=(45,0,0),aR=(34,-14,0),fR=(40,0,0),sw=(35,0,0),head=(6,0,8),cape=0); cam((0,6,1.85),9.2-3.7*q,4*(1-q),5,36)
    return a
@shot(12)
def d15():
    f=snow(); n=Bot('new',(0,0,0),180); 
    def a(u,t): q=eo(u); f.location.z=-t*2; n.pose(head=(0,0,-35*q),aR=(10,-16,0),cape=48,wave=t*13); cam((0,0,1.6),4.2+1.4*q,12-18*q,-3,28)
    return a
@shot(12)
def d16():
    h=lava(); n=Bot(); 
    def a(u,t): q=eo(u); h.location.z=t*3; n.pose(aR=(165,-12,0),fR=(8,0,0),sw=(80,0,0),aL=(20,25,0),fL=(50,0,0),chest=(-6,0,0),head=(-12,0,0),cape=35,wave=t*11); cam((0,0,1.75),6-1.2*q,-22+10*q,-10,30)
    return a
@shot(12)
def d17():
    meadow(); n=Bot(); 
    def a(u,t): w=t*17; n.pose(lL=(-48*math.cos(w),2,0),lR=(48*math.cos(w),-2,0),kL=(40,0,0),kR=(40,0,0),aL=(50*math.cos(w),8,0),aR=(-40*math.cos(w)-15,-12,0),fL=(60,0,0),fR=(10,0,0),sw=(-50,0,0),chest=(20,0,0),head=(-14,0,0),cape=72,wave=w); n.root.rotation_euler[2]=math.radians(48); n.root.location=(-.9+1.8*u,.8-1.6*u,.06*abs(math.sin(w))); cam((-.6+1.2*u,0,1.1),5.4,6,4,34)
    return a
@shot(13)
def d18():
    city(); n=Bot(); B=cubes('beam',[(0,3.4,30,1.0,1.0,60,(1,1,1))],mat('bm',emit=(1,.45,.12),es=2.4)); b=burst(120,(1,.4,.08),(0,3.0,.4),4); light('POINT',(0,2.4,2.5),900,(1,.4,.1),1)
    def a(u,t): q=eo(u); B.scale=(.2+1.1*q,.2+1.1*q,1); b(t+.02); n.pose(aR=(12,-20,0),aL=(8,20,0),head=(4,0,0),cape=30,wave=t*14); cam((0,0,1.5),6.6-1.6*q,8-8*q,1,32)
    return a
@shot(12)
def d19():
    studio(); n=Bot(); 
    def a(u,t): q=eo(u); n.pose(head=(10-12*q,0,0),cape=8); cam((0,0,1.86),2.3-.75*q,0,0,50)
    return a
def run(name,frames=None,res=1080,out='/home/claude/op/fr',ext=''):
    f,n=S[name]; R.seed(sum(map(ord,name))); a=f(); s=bpy.context.scene; s.render.resolution_x=s.render.resolution_y=res; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.use_persistent_data=True
    if res>=1080: c=s.cycles;c.samples=4;c.use_adaptive_sampling=False;c.max_bounces=c.diffuse_bounces=c.glossy_bounces=1;c.denoising_quality='FAST';c.denoising_prefilter='FAST'
    for i in (range(n) if frames is None else frames):
        p=f'{out}/{name}_{i:03d}{ext}.jpg'
        if os.path.exists(p): continue
        a(i/max(1,n-1),i/30); facetags(); s.render.filepath=p; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    os.makedirs('/home/claude/op/fr',exist_ok=True); os.makedirs('/home/claude/op/pv',exist_ok=True)
    if sys.argv[1]=='pv':
        for k in (sys.argv[2].split(',') if len(sys.argv)>2 else S):
            t=time.time(); n=S[k][1]
            try: run(k,[2,n-3] if k!='s01' else [10,34,80],300,'/home/claude/op/pv')
            except Exception as e: import traceback; traceback.print_exc()
            print('PV',k,round(time.time()-t,1),flush=True)
    else:
        for k in sys.argv[2].split(','): t=time.time(); run(k); print('DONE',k,round(time.time()-t,1),flush=True)
