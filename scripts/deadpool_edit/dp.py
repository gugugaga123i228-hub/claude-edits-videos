from lib import *; import art
W,H,Y0=1080,1920,420; P=.3375; T0=9.0125; DUR=15.8; CARD0=14.98
SH=[('d1',129.75,.50,0,3.33),('d2',134.5,.42,3.33,5.13),('d4',92.6,.50,5.13,6.80),('d1',122.33,.45,6.80,8.44),('d1',115.33,.50,8.44,T0)]
Q=[('d2',94.85,.45),('d1',94.64,.62),('d4',54.7,.50),('d1',90.38,.52),('d4',18.3,.66),('d1',124.45,.38),('d4',104.75,.50),('d2',142.2,.52),('d1',92.9,.55),('d4',85.75,.76),('d2',106.2,.42),('d4',78.4,.52),('d1',56.6,.48),('d2',110.7,.42),('d4',126.9,.42),('d4',116.2,.42),('d4',132.3,.40),('d4',124.22,.55)]
for i,q in enumerate(Q): SH.append((*q,T0+P*i,T0+P*(i+1)))
SH.append(('d1',60.0,.50,T0+P*len(Q),DUR)); S=Src(); CL=[S.load(s,t0,min(b-a,1.9 if i==len(SH)-1 else 9)+.1,138) for i,(s,t0,cx,a,b) in enumerate(SH)]
TX=art.text(['я: сегодня лягу пораньше','я в 3 часа ночи:'],68,1080,[(0,1,1,1),(1,1,1,1)],(0,0,0,1),8,gap=1.2)
LUT=np.clip(128+(255*(np.arange(256)/255.)**.86-128)*1.10+4,0,255).astype(np.uint8); C=M=None
def slow(im,u,L):
    k=min(len(im)-1.001,u/L*(len(im)-1)); j=int(k); r=k-j; return cv2.addWeighted(im[j],1-r,im[j+1],r,0)
def sq(t):
    i=max(j for j in range(len(SH)) if SH[j][3]<=t+1e-4); s,t0,cx,a,b=SH[i]; im,fr=CL[i]; u=t-a; f=im[min(len(im)-1,int(u*fr+.01))] if i!=3 else slow(im,u,b-a); x=min(1,u/(b-a)); z=1.02+(.10*x if i<4 else .09*math.exp(-u/.10)+.05*x)
    f=crop(f,cx,.5,z,W); f=cv2.addWeighted(f,1.45,cv2.GaussianBlur(f,(0,0),1.5),-.45,0); h=cv2.cvtColor(cv2.LUT(f,LUT),40); h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.2); f=cv2.cvtColor(h,54)
    if i>=4:
        fl=.92*max(0,1-u/.17)**1.3
        if i==4: fl=max(fl,.6*max(0,1-abs(u-.26)/.10))
        if fl>.01: f=cv2.addWeighted(f,1-fl,np.full_like(f,255),fl,0)
    return f
def frame(t):
    global C,M
    f=sq(t)
    if t>CARD0:
        if C is None: C=endcard.card(sq(CARD0)); M=endcard.mask()
        f=endcard.put(f,C,M,t,CARD0,DUR,fade=.7,text=.15,tdur=.35,off=.3)
    o=np.zeros((H,W,3),np.uint8); o[Y0:Y0+W]=f
    if 0: k=1-max(0,(t-CARD0)/.4); a=TX[...,3:]/255.*k; y=190; h=TX.shape[0]; o[y:y+h]=np.clip(o[y:y+h]*(1-a)+TX[...,:3]*k,0,255).astype(np.uint8)
    return o
if __name__=='__main__':
    if sys.argv[1]=='-': sheet(frame,[.1,2.5,3.5,4.9,5.3,6.6,7,8.3]+[a+.2 for _,_,_,a,b in SH[4:-1]]+[15.12,15.6],'dp.jpg',200,356,14)
    else:
        w=writer(sys.argv[1],W,H,'dp.wav',DUR)
        for n in range(int(DUR*F)): w.stdin.write(frame(n/F)[...,::-1].tobytes())
        w.stdin.close(); w.wait()
