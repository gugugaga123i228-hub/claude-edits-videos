import cv2,numpy as np,sys
n=sys.argv[1];c=cv2.VideoCapture('s/%s.mp4'%n);f=c.get(5);r=[];k=0
while 1:
    ok,x=c.read()
    if not ok:break
    z=x[int(.03*x.shape[0]):int(.25*x.shape[0]),int(.80*x.shape[1]):].astype(int);r.append(((z[...,2]>150)&(z[...,1]<60)&(z[...,0]<60)).sum());k+=1
r=np.array(r,float);r=cv2.blur(r.reshape(-1,1),(1,5)).ravel();g=int(.1*f);o=[]
for i in range(g,len(r)-int(.5*f)):
    d=np.median(r[i+g//2:i+int(.4*f)])-np.median(r[max(0,i-int(.3*f)):i])
    o.append((d,i))
d=np.zeros(len(r));
for a,i in o:d[i]=a
K=[i for i in range(len(d)) if d[i]>250 and d[i]==d[max(0,i-int(.35*f)):i+int(.35*f)].max()]
print(n,len(K),[round(i/f,2) for i in K]);np.save(n+'_k.npy',np.array(K)/f)
o=[]
for i in K[:72]:
    t=[]
    for q in(-.25,-.05,.12):
        c.set(1,max(0,int(i+q*f)));x=c.read()[1];h,w=x.shape[:2];x=x[:,(w-h)//2:(w+h)//2];t.append(cv2.resize(x,(104,104),interpolation=3))
    t=np.hstack(t);cv2.putText(t,'%.2f'%(i/f),(2,12),0,.45,(0,0,0),3);cv2.putText(t,'%.2f'%(i/f),(2,12),0,.45,(0,255,255),1);o.append(t)
while len(o)%6:o.append(o[0]*0)
cv2.imwrite(n+'_k.jpg',np.vstack([np.hstack(o[i:i+6]) for i in range(0,len(o),6)]))
