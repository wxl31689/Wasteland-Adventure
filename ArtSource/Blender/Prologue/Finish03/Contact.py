"""Blender 4.5.3. Static, cosine-weighted floor visibility in original room coordinates.
Run in background with the main project root after --. No .blend is saved.
"""
from pathlib import Path
import sys, json, math, time
import bpy as b, addon_utils
from mathutils import Vector, bvhtree
import numpy as np

project=Path(sys.argv[sys.argv.index('--')+1])
rooms=project/'ArtSource/Blender/Prologue/Rooms02'
out=rooms.parent/'Finish03'
out.mkdir(parents=True,exist_ok=True)
dims=json.loads((rooms/'Reports/Layout.json').read_text(encoding='utf-8'))
print('Blender',b.app.version_string,'Cycles',bool(b.context.preferences.addons.get('cycles')),'FBX',addon_utils.check('io_scene_fbx'),flush=True)
assert b.app.version[:3]==(4,5,3) and b.context.preferences.addons.get('cycles')
for room in ('Home','Station'):
    target=out/('T_PR03_Contact_'+room+'.png')
    if target.exists():
        print('existing',target);continue
    t=time.time()
    b.ops.wm.open_mainfile(filepath=str(rooms/('PR02_'+room+'_Cycles.blend')),load_ui=False)
    d=dims['Home' if room=='Home' else 'Police']
    x0,x1=[x*.01 for x in d['bx']];y0,y1=[x*.01 for x in d['by']]
    verts=[];polys=[]
    for ob in b.context.scene.objects:
        if ob.type!='MESH' or ob.hide_render or ob.get('role') in ('View','Glow','Floor','Roof'):continue
        if any(n in ob.name for n in ('CoffeeCup','PickupSlip','Floor','Rug','Runner','Mat','Ceiling')):continue
        if min((ob.matrix_world@Vector(v)).z for v in ob.bound_box)>.94:continue
        m=ob.data
        off=len(verts)
        verts.extend([ob.matrix_world@v.co for v in m.vertices])
        polys.extend([tuple(off+i for i in p.vertices) for p in m.polygons])
    tree=bvhtree.BVHTree.FromPolygons(verts,polys)
    print(room,len(verts),len(polys),'BVH ready',flush=True)
    assert len(verts)>5000
    w,h,s=1024,512,18
    dirs=[]
    for j in range(s):
        a=j*2.39996323
        r=math.sqrt((j+.5)/s)
        dirs.append(Vector((math.cos(a)*r,math.sin(a)*r,math.sqrt(1-r*r))))
    a=np.ones((h,w),dtype=np.float32)
    cast=tree.ray_cast
    for y in range(h):
        px=x1-(y+.5)*(x1-x0)/h
        for x in range(w):
            origin=Vector((px,y0+(x+.5)*(y1-y0)/w,.018))
            occluded=0.
            for dr in dirs:
                dist=cast(origin,dr,.97)[3]
                if dist is not None:
                    occluded+=(1-dist/.97)**2
            a[y,x]=1-.86*occluded/s
        if y%100==0: print(room,y,round(time.time()-t,1),flush=True)
    soft=a.copy()
    for _ in range(4):
        p=np.pad(soft,1,mode='edge')
        soft=(p[1:-1,:-2]+p[1:-1,2:]+p[2:,1:-1]+p[:-2,1:-1]+4*soft)*.125
    vis=np.repeat((.34*a+.66*soft)[:,:,None],4,axis=2)
    vis[:,:,3]=1
    assert .08<float(vis.min())<.83 and float(vis.mean())>.68
    img=b.data.images.new('Floor visibility',width=w,height=h,alpha=False,float_buffer=False)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(vis.ravel())
    img.file_format='PNG';img.filepath_raw=str(target);img.save()
    print('CONTACT_OK',room,round(float(vis.min()),3),round(float(vis.mean()),3),target.stat().st_size,flush=True)
