import cv2,numpy as np
c=cv2.VideoCapture('s/tr.mp4'); fr=24; p=None; d=[]; T=[]
while True:
    ok,f=c.read()
    if not ok: break
    g=cv2.resize(f,(96,54),interpolation=cv2.INTER_AREA).astype(int); d.append(0 if p is None else np.abs(g-p).mean()); p=g; T.append(cv2.resize(f,(256,144),interpolation=cv2.INTER_AREA))
d=np.array(d); cut=[0]
for i in range(2,len(d)-2):
    if d[i]>18 and d[i]>2.2*np.median(d[max(0,i-8):i+9])+4 and i-cut[-1]>6: cut.append(i)
cut.append(len(T)); np.save('cut.npy',cut); ims=[]
for a,b in zip(cut,cut[1:]):
    n=max(1,min(4,round((b-a)/24/1.0)))
    for k in range(n):
        j=int(a+(b-a)*(k+.5)/n); im=T[j].copy(); cv2.putText(im,'%.2f'%(j/24)+('*' if k==0 else ''),(3,14),0,.5,(0,0,0),3); cv2.putText(im,'%.2f'%(j/24)+('*' if k==0 else ''),(3,14),0,.5,(0,255,255),1); ims.append(im)
print(len(cut),len(ims),np.round(np.array(cut)/24,2).tolist())
ims=[i for i in ims]
for q in range(0,len(ims),96):
    r=ims[q:q+96]
    while len(r)%8: r.append(r[0]*0)
    cv2.imwrite(f'sc{q//96}.jpg',np.vstack([np.hstack(r[i:i+8]) for i in range(0,len(r),8)]))
