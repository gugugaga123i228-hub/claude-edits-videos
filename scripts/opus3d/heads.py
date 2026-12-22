import sys;sys.path.insert(0,'.');from lib import *
for k in('new','old'):
    s=reset();b=Bot(k,sword=False);light('AREA',(-3,-4,4),300,(1,.9,.8),2,(0,0,1.8));light('AREA',(3,2,3),400,(1,.42,.12) if k=='new' else (.3,.6,1),2,(0,0,1.8))
    for o in list(bpy.data.objects):
        p=o; 
        while p and p!=b.head: p=p.parent
        if o.type=='MESH' and p is None: bpy.data.objects.remove(o)
    cam((0,0,2.12 if k=='new' else 2.05),3.4,-14,4,50);s.render.resolution_x=s.render.resolution_y=560;s.cycles.samples=16;s.render.filepath='/home/claude/op/head_%s.png'%k;bpy.ops.render.render(write_still=True)
