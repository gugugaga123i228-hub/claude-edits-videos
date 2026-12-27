import cv2,numpy as np,onnxruntime as ort,time
s=ort.InferenceSession('rvm.onnx',providers=['CPUExecutionProvider']); r=[np.zeros((1,1,1,1),np.float32)]*4; c=cv2.VideoCapture('r.mp4'); A=[]; t=time.time()
while 1:
    ok,f=c.read()
    if not ok: break
    x=cv2.cvtColor(f,4).transpose(2,0,1)[None].astype(np.float32)/255
    o=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.5],np.float32)}); r=o[2:6]; A.append((o[1][0,0]*255).astype(np.uint8))
A=np.stack(A); np.save('matte.npy',A); print(A.shape,'%.0fs'%(time.time()-t))
