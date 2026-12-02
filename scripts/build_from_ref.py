import json,sys
# usage: build.py name ref "srcA:tagA,srcB:tagB" "pick list" [v_intro_until]
name,ref,srcspec,picks=sys.argv[1:5]; import os; CYC=os.environ.get('CYC')=='1'; vint=float(sys.argv[5]) if len(sys.argv)>5 else 0
L=json.load(open('/home/claude/ref5/lib/refs.json'))[ref]
c=[0]+[x for x in L['cuts']]
m=[c[0]]
for x in c[1:]:
    if x-m[-1]>=float(os.environ.get('MINCUT','0.3')): m.append(x)
dur=L['dur']; bounds=m+[dur]
srcs=[];tags={}
for k,s in enumerate(srcspec.split(',')):
    f,t=s.split(':'); srcs.append([f,0.0,None]); tags[t]=k
S={t:json.load(open(f'shots_{t}.json')) for t in tags}
P=picks.split()
n=len(bounds)-1
print('shots needed',n,'picks',len(P))
cuts=[]
for k in range(n):
    p=P[k%len(P)]; t0,t1=bounds[k],bounds[k+1]
    v=0.85 if t0<vint else 1.0
    a,b=S[p[0]][int(p[1:])]; need=(t1-t0)*v
    room=max(0.05,b-a-need-0.05); st=a+0.03+((k*0.618)%1.0)*room if CYC else a+max(0.05,(b-a-need)/2)
    cuts.append([round(t0,3),round(t1,3),tags[p[0]],round(st,2),0.5,v,v,0])
cfg=dict(fps=30,size=[1080,1080],dur=round(dur+1.0,2),s0=0,aud=f'/home/claude/ref5/lib/{ref}.wav',srcs=srcs,
 cuts=cuts,accent_beats=[],acc_zoom=0,shake=0,tr=0.0,xfade=0.0,sat=1.05,bloom=0.06,gain=1.0,lift=0,punch=0,punch_tau=0.07,punch_blur=0,
 drift=0.03,z0=1.025,rgb=0,end_tr=0.8,tone=0.12,tint=0.4,sharp=0.3,grain=0,crf=15,sfx=[])
json.dump(cfg,open(name+'.json','w'))
