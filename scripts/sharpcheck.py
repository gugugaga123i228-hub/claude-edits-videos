# usage: python3 sharpcheck.py file.mp4 ...  -> real-detail score; <0.45 = upscaled/soft (looks ~480p), reject
import cv2,numpy as np,sys
for f in sys.argv[1:]:
    cap=cv2.VideoCapture(f); n=int(cap.get(7)); v=[]
    for i in np.linspace(n*0.1,n*0.9,12).astype(int):
        cap.set(1,i); ok,fr=cap.read()
        if not ok: continue
        g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY).astype(float); h,w=g.shape
        d=cv2.resize(cv2.resize(g,(w//2,h//2),interpolation=cv2.INTER_AREA),(w,h),interpolation=cv2.INTER_CUBIC)
        v.append(np.abs(g-d).mean())
    s=float(np.median(v)); print(f, round(s,2), 'OK' if s>=0.45 else 'SOFT - reject')
