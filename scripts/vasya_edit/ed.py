import sys,os; sys.path[:0]=['/home/claude/w5']
from lib import *
W=1080; P=.3937; D0=12.72; J=lambda j:D0+P*(j-31); N=lambda n:D0+P*n; DUR=25.0; CARD0=23.72
# start, source, source time, crop x, crop y centre (px of 1024), zoom
R=[(0,'e3',.25,.5,420,1.0),(J(2),'e3',6.95,.5,385,1.0),(J(4),'e3',9.5,.5,385,1.02),(J(6),'e3',13.5,.5,390,1.05),(J(8),'e3',14.9,.5,385,1.0),(J(10),'e3',26.9,.5,385,1.0),(J(12),'e3',41.9,.5,425,1.0),
(J(14),'e3',54.4,.5,370,1.0),(J(16),'e3',58.2,.5,420,1.0),(J(18),'e3',71.9,.5,385,1.0),(J(23),'e3',94.0,.5,385,1.0),(10.49,'e3',97.6,.5,385,1.0),(J(28),'e3',99.33,.5,385,1.0),(J(30),'e3',100.37,.5,425,1.15),
(N(0),'e3',100.85,.5,385,1.0),(N(2),'e3',103.7,.5,385,1.0),(N(3),'e3',118.85,.5,385,1.05),(N(4),'e4',55.0,.5,385,1.0),(N(5),'e4',71.6,.5,385,1.0),(N(6),'e4',103.75,.5,385,1.0),
(N(7),'e6',41.5,.5,430,1.25),(N(9),'e6',50.95,.5,385,1.0),(N(10),'e6',51.9,.5,430,1.25),(N(11),'e6',54.37,.5,385,1.0),(N(13),'e6',55.6,.5,385,1.0),(N(14),'e6',60.9,.5,430,1.6),(N(15),'e6',68.03,.5,385,1.0),(N(16),'e6',70.1,.5,385,1.05),(N(17),'e6',78.3,.5,385,1.0),
(N(18),'e9',128.6,.5,385,1.0),(N(19),'e9',131.3,.5,385,1.0),(N(20),'e9',132.65,.5,385,1.0),(N(22),'e9',136.5,.5,385,1.0),(N(23),'e9',139.1,.5,385,1.0),(N(24),'e9',143.2,.5,385,1.1),(N(25),'e9',146.0,.5,385,1.0)]
CT=[r[0] for r in R]+[DUR]
def raw():
    o=[]
    for i,r in enumerate(R):
        c=cv2.VideoCapture('s/%s.mp4'%r[1]); L=min(CT[i+1]-CT[i],1.8)+.12; a=int(round(r[2]*30)); c.set(1,a); o.append([c.read()[1] for _ in range(int(L*30)+2)])
    return o
if __name__=='__main__' and sys.argv[1]=='-':
    o=[]
    for i,fs in enumerate(raw()):
        q=[abs(cv2.resize(x,(64,64)).astype(int)-cv2.resize(y,(64,64))).mean() for x,y in zip(fs,fs[1:])]; k=[round((j+1)/30,2) for j,v in enumerate(q) if v>12]
        if k: print(i,R[i][1:3],'len',round(CT[i+1]-CT[i],2),'jump at',k)
        n=int(min(CT[i+1]-CT[i],1.75)*30)
        t=[]
        for j in (1,n//2,n-1):
            f=fs[j]; h=576/R[i][5]/2; y=int(np.clip(R[i][4],h,1024-h)); x=int(288); f=f[int(y-h):int(y+h),int(x-h):int(x+h)]; t.append(cv2.resize(f,(200,200),interpolation=3))
        t=np.hstack(t); cv2.putText(t,'%d %s %.1f  @%.2f'%(i,R[i][1],R[i][2],CT[i]),(4,15),0,.5,(0,0,0),3); cv2.putText(t,'%d %s %.1f  @%.2f'%(i,R[i][1],R[i][2],CT[i]),(4,15),0,.5,(0,255,255),1); o.append(t)
    while len(o)%3:o.append(o[0]*0)
    cv2.imwrite('p.jpg',np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]))
