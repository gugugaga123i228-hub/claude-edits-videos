# original drawn assets, BGRA uint8 (premultiplied by cairo)
import cairocffi as C,numpy as np,math,cv2
def surf(w,h): s=C.ImageSurface(C.FORMAT_ARGB32,w,h); return s,C.Context(s)
def arr(s): return np.frombuffer(bytes(s.get_data()),np.uint8).reshape(s.get_height(),s.get_stride()//4,4)[:,:s.get_width()].copy()
def rr(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def lin(x0,y0,x1,y1,st):
    g=C.LinearGradient(x0,y0,x1,y1)
    for o,r,gg,b,*a in st: g.add_color_stop_rgba(o,r,gg,b,a[0] if a else 1)
    return g
def rad(x,y,r,st,fx=0,fy=0):
    g=C.RadialGradient(x+fx,y+fy,0,x,y,r)
    for o,rr_,gg,b,*a in st: g.add_color_stop_rgba(o,rr_,gg,b,a[0] if a else 1)
    return g
def gift(w,h,base,dark,rib):
    s,c=surf(w+20,h+110); X,Y=10,95
    rr(c,X+8,Y+34,w-16,h-40,14); c.set_source(lin(X,0,X+w,0,[(0,*base),(.55,*base),(1,*dark)])); c.fill()
    for i in range(5):
        for j in range(3): c.arc(X+36+i*(w-72)/4,Y+70+j*(h-110)/2+(i%2)*10,6,0,7); c.set_source_rgba(1,1,1,.28); c.fill()
    c.rectangle(X+w/2-20,Y+34,40,h-40); c.set_source(lin(X+w/2-20,0,X+w/2+20,0,[(0,*rib),(.4,1,.97,.8),(1,*[v*.72 for v in rib])])); c.fill()
    rr(c,X,Y,w,46,12); c.set_source(lin(0,Y,0,Y+46,[(0,*[min(1,v*1.18+.05) for v in base]),(1,*dark)])); c.fill()
    c.rectangle(X+w/2-22,Y,44,46); c.set_source_rgb(*rib); c.fill()
    for sg in(-1,1):
        c.save(); c.translate(X+w/2,Y+4); c.scale(sg,1); c.move_to(0,0); c.curve_to(20,-80,105,-95,100,-42); c.curve_to(96,-8,40,2,0,0); c.set_source(lin(0,-80,60,0,[(0,1,.95,.7),(1,*[v*.8 for v in rib])])); c.fill_preserve(); c.set_source_rgba(.4,.2,0,.35); c.set_line_width(3); c.stroke(); c.restore()
    c.arc(X+w/2,Y,17,0,7); c.set_source_rgb(*[min(1,v*1.05) for v in rib]); c.fill()
    return arr(s)
def bauble(r,base,dark):
    s,c=surf(2*r+20,2*r+70); X,Y=r+10,r+55
    c.arc(X,Y-r-22,13,0,7); c.set_source_rgb(.95,.8,.35); c.set_line_width(6); c.stroke(); rr(c,X-20,Y-r-14,40,24,6); c.set_source(lin(X-20,0,X+20,0,[(0,.75,.55,.15),(.5,1,.92,.6),(1,.7,.5,.15)])); c.fill()
    c.arc(X,Y,r,0,7); c.set_source(rad(X,Y,r*1.15,[(0,*[min(1,v+.35) for v in base]),(.45,*base),(1,*dark)],-r*.35,-r*.4)); c.fill()
    c.save(); c.arc(X,Y,r,0,7); c.clip(); c.set_line_width(r*.09); c.set_source_rgba(1,.9,.55,.95)
    for dy in(-.22,.22):
        c.move_to(X-r,Y+dy*r); 
        for k in range(9): c.line_to(X-r+2*r*(k+1)/9,Y+dy*r+(r*.09 if k%2 else -r*.09))
        c.stroke()
    c.restore(); c.save(); c.translate(X-r*.4,Y-r*.5); c.rotate(-.6); c.scale(1,.5); c.arc(0,0,r*.26,0,7); c.restore(); c.set_source_rgba(1,1,1,.75); c.fill()
    return arr(s)
def flake(r,lw=None,kind=0):
    n=2*r+24; s,c=surf(n,n); c.translate(n/2,n/2); c.set_line_cap(1); lw=lw or max(2,r*.07); c.set_source_rgba(1,1,1,1)
    for i in range(6):
        c.save(); c.rotate(i*math.pi/3); c.set_line_width(lw); c.move_to(0,0); c.line_to(0,-r); c.stroke()
        for p,l in (((.38,.30),(.62,.26),(.83,.15)) if kind==0 else ((.5,.36),(.78,.2))):
            for sg in(-1,1): c.move_to(0,-r*p); c.line_to(sg*r*l*.87,-r*(p+l*.5)); c.set_line_width(lw*.8); c.stroke()
        c.restore()
    c.set_line_width(lw*.7)
    for k in range(7): (c.move_to if k==0 else c.line_to)(r*.2*math.sin(k*math.pi/3),-r*.2*math.cos(k*math.pi/3))
    c.stroke(); return arr(s)
def bulb(r,col):
    s,c=surf(4*r,5*r); X,Y=2*r,2.6*r; rr(c,X-r*.45,Y-r*1.65,r*.9,r*.8,r*.15); c.set_source_rgb(.12,.3,.18); c.fill()
    c.move_to(X-r*.4,Y-r*.9); c.curve_to(X-r*1.3,Y-r*.1,X-r*.7,Y+r*1.2,X,Y+r*1.7); c.curve_to(X+r*.7,Y+r*1.2,X+r*1.3,Y-r*.1,X+r*.4,Y-r*.9); c.close_path(); c.set_source(rad(X,Y,r*1.6,[(0,1,1,.9),(.35,*[min(1,v+.25) for v in col]),(1,*col)])); c.fill(); return arr(s)
def text(lines,size,W,fill,stroke,sw,font='Rubik',gap=1.02):
    import cairocffi; s,c=surf(W,int(size*gap*len(lines)+size*.6)); c.select_font_face(font,0,1); c.set_font_size(size); c.set_line_join(1)
    for i,l in enumerate(lines):
        e=c.text_extents(l); x=W/2-e[2]/2-e[0]; y=size*(1.0+i*gap); c.move_to(x,y); c.text_path(l); c.set_source_rgba(*stroke); c.set_line_width(sw); c.stroke_preserve(); c.set_source(lin(0,y-size*.78,0,y+size*.05,fill)); c.fill()
    return arr(s)
def sleigh():
    s,c=surf(620,170); c.set_source_rgba(.03,.03,.10,1); c.set_line_cap(1)
    def deer(x,y,k):
        c.save(); c.translate(x,y); c.rotate(k); c.scale(1.15,1.15); c.save(); c.scale(1,.42); c.arc(0,0,27,0,7); c.restore(); c.fill(); c.set_line_width(5)
        for a,b in(((-20,4),(-36,24)),((-16,4),(-20,28)),((18,4),(38,18)),((14,4),(28,26))): c.move_to(*a); c.line_to(*b); c.stroke()
        c.set_line_width(10); c.move_to(20,-3); c.line_to(34,-22); c.stroke(); c.save(); c.translate(40,-25); c.scale(1,.55); c.arc(0,0,11,0,7); c.restore(); c.fill(); c.set_line_width(3)
        for d in(-1,1): c.move_to(33,-30); c.line_to(30+d*6,-48); c.line_to(24+d*13,-54); c.move_to(30+d*6,-44); c.line_to(36+d*8,-52); c.stroke()
        c.restore()
    for i,(x,y) in enumerate(((250,92),(355,74),(460,58))): deer(x,y,-.12)
    c.set_line_width(2); c.move_to(120,95); c.curve_to(250,90,380,62,480,48); c.stroke()
    c.move_to(20,80); c.curve_to(26,128,60,134,112,130); c.curve_to(136,124,140,104,134,86); c.curve_to(110,102,90,102,72,98); c.curve_to(48,96,38,84,20,80); c.fill(); c.set_line_width(5); c.move_to(22,146); c.line_to(130,144); c.curve_to(150,142,152,126,146,120); c.stroke(); c.move_to(44,130); c.line_to(44,146); c.move_to(104,130); c.line_to(104,146); c.stroke()
    c.arc(84,80,24,0,7); c.fill(); c.arc(92,48,14,0,7); c.fill(); c.move_to(78,42); c.curve_to(84,18,66,14,58,30); c.line_to(106,42); c.fill(); c.arc(56,32,6,0,7); c.fill(); c.arc(44,78,26,0,7); c.fill(); return arr(s)
def world(W,H):
    rng=np.random.default_rng(4); s,c=surf(W,H); c.set_source(lin(0,0,0,H,[(0,.03,.03,.16),(.35,.10,.09,.36),(.62,.32,.20,.55),(.78,.72,.45,.66),(1,.8,.6,.75)])); c.paint()
    for _ in range(260): x,y=rng.random()*W,rng.random()**1.5*H*.6; c.arc(x,y,rng.random()*2.2+.5,0,7); c.set_source_rgba(1,1,1,.25+.7*rng.random()); c.fill()
    mx,my=W*.80,H*.13; c.arc(mx,my,230,0,7); c.set_source(rad(mx,my,230,[(0,1,.95,.8,.55),(.4,1,.9,.75,.16),(1,1,.9,.8,0)])); c.fill(); c.arc(mx,my,82,0,7); c.set_source(rad(mx,my,95,[(0,1,1,.95),(1,.98,.88,.7)],-20,-20)); c.fill()
    def hill(y0,a,f,p,top,bot):
        c.move_to(0,H)
        for x in range(0,W+20,20): c.line_to(x,y0+a*math.sin(x*f+p)+a*.4*math.sin(x*f*2.3+p*2))
        c.line_to(W,H); c.close_path(); c.set_source(lin(0,y0-a,0,H,[(0,*top),(1,*bot)])); c.fill()
    def pine(x,y,h,d):
        for i in range(4):
            w=h*(.18+.075*i); t=y-h+h*.2*i; c.move_to(x,t); c.curve_to(x+w*.4,t+h*.2,x+w*.7,t+h*.3,x+w,t+h*.38); c.curve_to(x+w*.4,t+h*.34,x-w*.4,t+h*.34,x-w,t+h*.38); c.curve_to(x-w*.7,t+h*.3,x-w*.4,t+h*.2,x,t); c.set_source_rgba(.06*d,.22*d,.26*d,1); c.fill()
            c.move_to(x,t); c.curve_to(x+w*.4,t+h*.2,x+w*.6,t+h*.26,x+w*.75,t+h*.31); c.curve_to(x+w*.3,t+h*.2,x+w*.1,t+h*.2,x,t+h*.16); c.curve_to(x-w*.1,t+h*.2,x-w*.3,t+h*.2,x-w*.6,t+h*.27); c.curve_to(x-w*.4,t+h*.2,x-w*.2,t+h*.1,x,t); c.set_source_rgba(.93,.95,1,.92); c.fill()
    hill(H*.66,55,.006,1.,(.55,.50,.82),(.45,.4,.75))
    for x,h in((60,330),(170,250),(290,210),(800,230),(930,300),(1050,360)): pine(x,H*.72+(x%90),h,1.25)
    hill(H*.74,38,.008,2.4,(.80,.78,.97),(.6,.58,.88))
    for x,h in((-10,560),(1085,600)): pine(x,H*.86,h,.9)
    hill(H*.84,30,.007,.3,(.97,.97,1),(.72,.74,.95)); return arr(s)[...,:3]
if __name__=='__main__':
    W=world(1080,1920); P=[gift(230,200,(.86,.12,.2),(.55,.03,.12),(1,.8,.3)),gift(230,200,(.1,.55,.42),(.03,.3,.25),(1,.85,.4)),bauble(80,(.85,.1,.2),(.4,0,.08)),bauble(80,(.15,.4,.9),(.03,.1,.4)),flake(150),flake(90,None,1),bulb(26,(1,.3,.2)),sleigh(),text(['З Новим','роком!'],190,1040,[(0,1,.97,.75),(.5,1,.8,.3),(1,.95,.5,.12)],(.25,.03,.12,1),26),text(['2027'],420,1080,[(0,1,.97,.75),(.5,1,.78,.28),(1,.9,.4,.1)],(.3,.03,.15,1),26)]
    o=W.copy(); y=20;x=20
    for p in P:
        h,w=p.shape[:2]
        if x+w>1075: x=20;y+=300
        h=min(h,1920-y); w=min(w,1080-x); a=p[:h,:w,3:]/255.; o[y:y+h,x:x+w]=(o[y:y+h,x:x+w]*(1-a)+p[:h,:w,:3]).astype(np.uint8); x+=w+15
    cv2.imwrite('art.jpg',np.hstack([W,o]))
