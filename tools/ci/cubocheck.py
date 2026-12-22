"""Clipping test for CuboLab: every clay person against each other and against everything else on screen.
    python tools/ci/cubocheck.py aniversario 0.5 [t0 t1]
Prints who sits inside what, how deep (a person is 1 unit tall) and when. Light effects (flash, strips) can be ignored."""
import sys,importlib,time
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','explainer'))
import numpy as np
name,step=sys.argv[1],float(sys.argv[2]); sys.argv=[name]+sys.argv[3:]
m=importlib.import_module(name)
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as wc
sc,O=m.build(); N=m.N; t0=time.time()
def root(o):
    while o.parent: o=o.parent
    return o
cache={}
def geo(o,dg):
    k=o.data.name
    if k not in cache or o.data.shape_keys:
        me=o.evaluated_get(dg).to_mesh(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",v)
        cache[k]=(v.reshape(-1,3),[tuple(p.vertices) for p in me.polygons])
    return cache[k]
worst={}
for i in range(int(float(sys.argv[1])*24) if len(sys.argv)>1 else 0,int(float(sys.argv[2])*24) if len(sys.argv)>2 else N,max(1,int(step*24))):
    if time.time()-t0>110: print("stopped at",round(i/24,1)); break
    m.pose(sc,O,i); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); cam=sc.camera
    L=[]
    for o in sc.objects:
        if o.type!="MESH" or o.hide_render or not o.data.polygons: continue
        M=np.array(o.matrix_world)
        if abs(np.linalg.det(M[:3,:3]))<1e-9: continue
        v,f=geo(o,dg)
        if len(v)>30000: continue
        w=v@M[:3,:3].T+M[:3,3]; r=root(o)
        L.append([o.name,r.name,w,f,w.min(0),w.max(0),None])
    P=[x for x in L if "person" in x[1].lower() or x[1].lower().startswith(("p","you","voce"))] 
    ppl={x[1] for x in P if any(k in x[0].lower() for k in ("head","torso","body","leg"))}
    P=[x for x in L if x[1] in ppl]
    for a in P:
        for b in L:
            if a[1]==b[1] or (b[1] in ppl and b[1]<a[1]): continue
            if (a[4]>b[5]).any() or (b[4]>a[5]).any(): continue
            k=((a[2]>b[4])&(a[2]<b[5])).all(1)
            q=a[2][k]
            if not len(q): continue
            if b[6] is None: b[6]=BVHTree.FromPolygons([Vector(p) for p in b[2]],b[3])
            d=0
            for p in q[::max(1,len(q)//200)]:
                h=b[6].find_nearest(Vector(p))
                if h[0] is not None and (Vector(p)-h[0]).dot(h[1])<0: d=max(d,h[3])
            size=float((a[5]-a[4]).max())
            if d>0.05:
                e=wc(sc,cam,Vector(q[0])); key=(a[1].split('.')[0],a[0].split('.')[0],b[0].split('.')[0])
                if d>worst.get(key,(0,))[0]: worst[key]=(round(d,3),round(i/24,1),0<e.x<1 and 0<e.y<1)
print(name,"roots",len(ppl),"objs",len(L),"time",round(time.time()-t0))
for k,v in sorted(worst.items(),key=lambda x:-x[1][0])[:14]:
    if v[2]: print("   ",*k,v)
