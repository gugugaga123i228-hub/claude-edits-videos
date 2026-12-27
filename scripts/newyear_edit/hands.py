import cv2,numpy as np,mediapipe as mp
H=mp.solutions.pose.Pose(model_complexity=2,smooth_landmarks=True); c=cv2.VideoCapture('r.mp4'); R=[]
while 1:
    ok,f=c.read()
    if not ok: break
    g=cv2.LUT(f,np.uint8(255*(np.arange(256)/255)**.6)); r=H.process(cv2.cvtColor(g,4)); R.append([[p.x*576,p.y*1024,p.visibility] for p in r.pose_landmarks.landmark] if r.pose_landmarks else np.full((33,3),np.nan).tolist())
R=np.array(R); np.save('pose.npy',R); print(R.shape,'missing',np.isnan(R[:,0,0]).sum())
