import cv2,glob,json,numpy as np
H={'a1':(87,40,20,20),'a2':(78,15,28,30),'a3':(60,28,70,60),'a4':(95,30,58,70),'a5':(62,30,60,70),'d01':(65,2,95,110),'d02':(32,8,78,105),'d03':(100,30,45,45),'d05':(30,0,125,120),'d06':(30,0,125,150),'d07':(50,10,40,45),'d08':(55,10,90,110),'d09':(55,8,95,125),'d10':(55,5,90,120),'d11':(95,45,35,25),'d12':(40,0,120,130),'d13':(75,0,110,150),'d14':(20,0,150,180),'d15':(35,8,95,95),'d16':(50,0,110,100),'d17':(40,5,100,130),'d18':(45,5,90,110),'d19':(30,0,130,150)}
O={}
for n,b in H.items():
    F=[cv2.imread(f) for f in sorted(glob.glob(f'fr/{n}_*.jpg'))];S=.5;F=[cv2.resize(f,None,fx=S,fy=S) for f in F];m=len(F)-1 if n=='a5' else len(F)//2
    k=1080/212*S;bb=tuple(int(max(1,v*k)) for v in b);P=[None]*len(F);P[m]=bb
    if n=='a5':P=[bb]*len(F)
    else:
        for rng in(range(m+1,len(F)),range(m-1,-1,-1)):
            t=cv2.TrackerCSRT_create();t.init(F[m],bb);l=bb
            for i in rng:
                ok,r=t.update(F[i]);l=r if ok else l;P[i]=l
    c=np.array([[(p[0]+p[2]/2)/S,p[1]/S] for p in P],float)
    if len(c)>5: q=np.pad(c,((2,2),(0,0)),'edge');c=np.stack([q[i:i+5].mean(0) for i in range(len(c))])
    O[n]=c.tolist()
json.dump(O,open('trk.json','w'))
