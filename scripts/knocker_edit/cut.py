# lossless crops of every shot (with a small spare tail) -> c/NAME.npy-like mkv; text/caption clean-up
import cv2,numpy as np,subprocess,os
from shots import *
os.makedirs('c',exist_ok=True); st=[]
for nm,src,t0,b,cx,cy,h in I+S:
    c=cv2.VideoCapture(f's/{src}.mp4'); fr=c.get(5); W,H=int(c.get(3)),int(c.get(4)); f0=int(round(t0*fr)); c.set(1,f0); n=int((b*P+.12+(1.2 if nm=='z0' else 0))*fr)+2
    s=min(h,W,H); x=int(np.clip(cx*W-s/2,0,W-s)); y=int(np.clip(cy*H-s/2,0,H-s)); s-=s%2; o=[]
    for i in range(n):
        ok,f=c.read()
        if not ok: break
        if src=='t2' and t0>1.8:
            m=np.zeros((H,W),np.uint8); r=f[60:112,50:530]; g=r.min(2); m[60:112,50:530]=((g>150)|((g.astype(int)-cv2.GaussianBlur(g,(0,0),6).astype(int))>18)).astype(np.uint8)*255; f=cv2.inpaint(f,cv2.dilate(m,np.ones((3,3),np.uint8)),3,cv2.INPAINT_TELEA)
        if src=='oop':
            a0,a1,b0,b1=int(.47*H),int(.535*H),int(.33*W),int(.67*W); r=f[a0:a1,b0:b1]; g=r.min(2).astype(int); m=np.zeros((H,W),np.uint8); m[a0:a1,b0:b1]=((g-cv2.GaussianBlur(r.min(2),(0,0),5).astype(int))>14).astype(np.uint8)*255; f=cv2.inpaint(f,cv2.dilate(m,np.ones((3,3),np.uint8)),3,cv2.INPAINT_TELEA)
        if src in('hei','t3','dn') and nm!='a0':
            q=max(6,int(round(H*.0125))) if src=='hei' else (14 if src=='t3' else 20); X,Y=W//2,H//2; m=np.zeros((H,W),np.uint8); th=2 if src=='t3' else 3; m[Y-q:Y+q+1,X-th:X+th+1]=255; m[Y-th:Y+th+1,X-q:X+q+1]=255
            if src=='hei': m[:]=0; m[517:560,955:966]=255; m[532:544,939:981]=255; m[568:591,926:995]=255
            f=cv2.inpaint(f,m,3,cv2.INPAINT_TELEA)
        o.append(f[y:y+s,x:x+s])
    w=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {s}x{s} -r {fr} -i - -c:v ffv1 c/{nm}.mkv',shell=True,stdin=subprocess.PIPE); w.communicate(np.stack(o).tobytes())
    for k in(0,int(b*P*fr/2),int(b*P*fr)-1):
        k=min(k,len(o)-1); q=cv2.resize(o[k],(210,210)); cv2.putText(q,f'{nm} {k}/{len(o)}',(3,14),0,.45,(0,255,255),1); st.append(q)
while len(st)%12: st.append(st[0]*0)
cv2.imwrite('cut.jpg',np.vstack([np.hstack(st[i:i+12]) for i in range(0,len(st),12)]))
