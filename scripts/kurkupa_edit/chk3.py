import cv2,numpy as np,subprocess,soundfile as sf,sys
c=cv2.VideoCapture('kurkupa_v3.mp4');p=None;d=[]
while 1:
    ok,f=c.read()
    if not ok: break
    g=cv2.resize(cv2.cvtColor(f[420:1500],6),(180,180)).astype(int); d.append(0 if p is None else abs(g-p).mean()); p=g
sys.argv=['x','x']; import comp3 as K
print('frames',len(d)); print('cuts',[ '%.2f:%+.0fms'%(a,(int(np.argmax(d[int(round(a*60))-6:int(round(a*60))+7]))-6)*1000/60) for a,_ in K.T])
subprocess.run('ffmpeg -v error -y -i kurkupa_v3.mp4 o.wav; ffmpeg -v error -y -i /home/claude/kr/r.mp4 -ar 44100 ref.wav',shell=True); a,sr=sf.read('o.wav'); b,_=sf.read('ref.wav')
for x0,x1 in((1,4),(5,9),(11,14),(17,20),(21,24),(24,26.5)):
    x=a[int(x0*sr):int(x1*sr),0]; r=max((np.corrcoef(x,b[int(x0*sr)+d:int(x0*sr)+d+len(x),0])[0,1],d) for d in range(-900,901,30)); print('%g-%g s: match with the reference %.2f, lag %.0f ms, rms ours %.2f ref %.2f'%(x0,x1,r[0],r[1]/sr*1000,x.std(),b[int(x0*sr):int(x1*sr),0].std()))
print('peak',abs(a).max())
