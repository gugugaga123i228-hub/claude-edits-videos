import cv2,numpy as np,sys
n=sys.argv[1]; c=cv2.VideoCapture(f's/{n}.mp4'); fr=c.get(5); p=None; d=[]; T=[]
while True:
    ok,f=c.read()
    if not ok: break
    g=cv2.resize(f,(96,54),interpolation=cv2.INTER_AREA).astype(int); d.append(0 if p is None else np.abs(g-p).mean()); p=g; T.append(cv2.resize(f,(232,130),interpolation=cv2.INTER_AREA))
d=np.array(d); cut=[0]
for i in range(2,len(d)-2):
    if d[i]>15 and d[i]>2.2*np.median(d[max(0,i-8):i+9])+4 and i-cut[-1]>6: cut.append(i)
cut.append(len(T)); ims=[]
for a,b in zip(cut,cut[1:]):
    k0=max(1,min(4,round((b-a)/fr/1.1)))
    for k in range(k0):
        j=int(a+(b-a)*(k+.5)/k0); im=T[j].copy(); s='%.1f'%(j/fr)+('*%.1f-%.1f'%(a/fr,b/fr) if k==0 else ''); cv2.putText(im,s,(3,12),0,.42,(0,0,0),3); cv2.putText(im,s,(3,12),0,.42,(0,255,255),1); ims.append(im)
print(n,len(cut),len(ims))
while len(ims)%9: ims.append(ims[0]*0)
cv2.imwrite(f'sc_{n}.jpg',np.vstack([np.hstack(ims[i:i+9]) for i in range(0,len(ims),9)]))
