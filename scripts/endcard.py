"""Old watermark card, background colour taken from the last shot.  All images BGR uint8."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/opentype/inter/Inter-Black.otf'; FM='/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def end_color(frame):
    """dominant vivid colour of the frame -> BGR of the bottom of the gradient"""
    s=cv2.resize(frame,(160,160),interpolation=cv2.INTER_AREA); h=cv2.cvtColor(s,cv2.COLOR_BGR2HSV).astype(np.float32)
    w=((s.max(2).astype(np.float32)-s.min(2))/255)**4.5; H=np.bincount(h[...,0].astype(int).ravel(),w.ravel(),180)
    k=np.exp(-.5*(np.arange(-15,16)/6.)**2); H=np.convolve(np.r_[H[-15:],H,H[:15]],k,'same')[15:-15]; hue=int(H.argmax())
    m=np.abs((h[...,0]-hue+90)%180-90)<12; sat=float((h[...,1][m]*w[m]).sum()/max(1e-6,w[m].sum())) if m.any() else 0
    sat=min(225,max(180,sat*1.2)) if float(w.mean())>.0002 else 25   # grey shot -> nearly grey card
    b=cv2.cvtColor(np.uint8([[[hue,int(sat),200]]]),cv2.COLOR_HSV2BGR)[0,0].astype(np.float32)
    return b*(74./max(1.,float(b@np.array([.114,.587,.299]))))
def card(frame,W=1080,H=1080):
    c=np.clip(end_color(frame),0,215); k=np.linspace(0,1,H)[:,None,None]
    g=np.zeros((H,W,3),np.float32); g[:]=(c*.16+4)*(1-k)+c*k
    g+=np.random.RandomState(1).uniform(-.5,.5,(H,W,1)); return np.clip(g,0,255).astype(np.uint8)
def mask(W=1080,H=1080):
    m=Image.new('L',(W,H)); d=ImageDraw.Draw(m)
    for s,y,f in(('ИИ-ЭДИТЫ',H//2-120,ImageFont.truetype(FB,150)),('@claude.edits2',H//2+70,ImageFont.truetype(FM,70))): d.text(((W-d.textlength(s,font=f))/2,y),s,font=f,fill=255)
    return np.repeat(np.array(m)[...,None],3,2)
def put(out,CARD,MASK,t,t0,DUR,fade=1.25,text=.45,tdur=.7,off=.5):
    """blur + dissolve `out` into the card from t0, text rises after `text` s, everything fades at DUR"""
    if t<=t0: return out
    e=min(1,(t-t0)/fade); e=e*e*(3-2*e); out=cv2.addWeighted(cv2.GaussianBlur(out,(0,0),.1+13*e),1-e,CARD,e,0)
    a=min(1,max(0,(t-t0-text)/tdur)); a=a*a*(3-2*a)
    if a>0: k=MASK/255.*a; out=(out*(1-k)+255*k).astype(np.uint8)
    return cv2.convertScaleAbs(out,alpha=min(1,max(0,(DUR-.05-t)/off)))
