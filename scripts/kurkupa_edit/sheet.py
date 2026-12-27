import cv2,sys,numpy as np
# time-exact thumbnails: name step out
o=[]
for n,step in [(a.split(':')[0],float(a.split(':')[1])) for a in sys.argv[2:]]:
    c=cv2.VideoCapture(f's/{n}.mp4'); f=c.get(5); N=int(c.get(7)); k=0; nxt=0.
    while c.grab():
        if k/f>=nxt:
            im=c.retrieve()[1]; im=cv2.resize(im,(120,int(120*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA)[:213]
            im=cv2.copyMakeBorder(im,0,213-im.shape[0],0,0,cv2.BORDER_CONSTANT); cv2.putText(im,'%s %.1f'%(n,k/f),(2,12),0,.4,(0,0,0),3); cv2.putText(im,'%s %.1f'%(n,k/f),(2,12),0,.4,(0,255,255),1); o.append(im); nxt+=step
        k+=1
C=17
while len(o)%C: o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+C]) for i in range(0,len(o),C)]))
