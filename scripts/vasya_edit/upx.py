import sys; sys.argv=['x','']
exec(open('/home/claude/kn/up.py').read().split("from shots")[0])
import pickle,time
import ed; from ed import R,raw,cv2,np
import ed1; OLD={r[1:]:z for r,z in zip(ed1.R,pickle.load(open('u1.pkl','rb')))}; t=time.time(); out=[]
with torch.inference_mode():
    for i,fs in enumerate(raw()):
        if R[i][1:] in OLD and len(OLD[R[i][1:]])>=len(fs): out.append(OLD[R[i][1:]]); continue
        z=[]; h=576/R[i][5]/2; y=int(np.clip(R[i][4],h,1024-h)); x=int(np.clip(R[i][3]*576,h,576-h)); p=None
        for f in fs:
            f=f[int(y-h):int(y+h),int(x-h):int(x+h)]
            if p is not None and np.abs(f.astype(int)-p).max()<3: z.append(z[-1]); continue
            p=f.astype(int)
            X=torch.from_numpy(cv2.resize(f,(384,384),interpolation=3)[...,::-1].copy()).permute(2,0,1)[None].float()/255
            with torch.autocast('cpu',torch.bfloat16): Y=m(X.to(memory_format=torch.channels_last)).float()
            Y=cv2.resize((Y[0].clamp(0,1)*255).byte().permute(1,2,0).numpy()[...,::-1],(1200,1200),interpolation=3); b=cv2.resize(f,(1200,1200),interpolation=2)
            z.append(cv2.imencode('.jpg',cv2.addWeighted(Y,.8,b,.2,0),[1,96])[1])
        out.append(z); print(i,len(z),round(time.time()-t),flush=True)
pickle.dump(out,open('u.pkl','wb')); print('done',flush=True)
