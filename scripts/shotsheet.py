import cv2,sys,json,numpy as np
src,tag=sys.argv[1],sys.argv[2]
c=cv2.VideoCapture(src);fps=c.get(5);p=None;i=0;cuts=[0];th=[]
while True:
    ok=c.grab()
    if not ok:break
    if i%2==0:
        ok,f=c.retrieve();g=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(64,36)).astype(float)
        if p is not None and np.abs(g-p).mean()>22: cuts.append(i/fps)
        p=g
    i+=1
cuts.append(i/fps);shots=[]
for a,b in zip(cuts,cuts[1:]):
    if b-a>=0.9: shots.append((round(a+0.08,2),round(b-0.08,2)))
tl=[]
for k,(a,b) in enumerate(shots):
    c.set(cv2.CAP_PROP_POS_MSEC,(a+b)/2*1000);ok,f=c.read()
    if not ok: continue
    h,w=f.shape[:2];x=(w-h)//2;t=cv2.resize(f[:,x:x+h],(150,150))
    if f.mean()<25: cv2.putText(t,'DARK',(40,80),0,0.6,(0,0,255),2)
    cv2.putText(t,f'{tag}{k}',(3,16),0,0.5,(0,255,255),2);tl.append(t)
cols=14;rows=(len(tl)+cols-1)//cols;sh=np.zeros((rows*150,cols*150,3),np.uint8)
for k,t in enumerate(tl): r,q=divmod(k,cols);sh[r*150:(r+1)*150,q*150:(q+1)*150]=t
cv2.imwrite(f'sheet_{tag}.jpg',sh);json.dump(shots,open(f'shots_{tag}.json','w'));print(tag,len(shots))
