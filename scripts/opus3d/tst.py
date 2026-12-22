import sys,glob;fr=sys.argv[1]=='fr';o=sys.argv[2];NN=eval(sys.argv[3]);sys.argv=['x','/home/claude/op/fr'];exec(open('/home/claude/op/comp.py').read().split("if __name__")[0])
if not fr:
    def load(n,k):
        f=min(glob.glob('/home/claude/op/pv/'+n+'_*.jpg'),key=lambda f:abs(int(f[-7:-4])-k));return cv2.resize(cv2.imread(f),(W,W),interpolation=cv2.INTER_CUBIC)
I=[]
for n in NN:
    x=cv2.resize(frame(n),(270,270),interpolation=cv2.INTER_AREA);cv2.putText(x,'%d %.2f'%(n,n/30),(4,14),0,.45,(0,255,0),1);I.append(x)
while len(I)%8:I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+8]) for k in range(0,len(I),8)]))
