"""Per-shape tendon, radial styloid, dorsal folds and tailored uniform cuff.
The finger pads, nails, thumb saddle and wrist bind transform remain fixed.
"""
import bpy as b
import hashlib,numpy as np
from mathutils.bvhtree import BVHTree

def sculpt(cat,folder,log,save,fbx,check,table):
    o=next(x for x in b.context.scene.objects if x.type=='MESH')
    m=o.data
    n=o.name
    keys=m.shape_keys.key_blocks
    P=table(keys[0].data,'co')*1000
    x,y,z=P.T
    lo=lambda a:np.clip(a,0,1)
    bell=lambda x:np.exp(-x*x)
    # Distribute tendons from the radius and ulna to their respective knuckles.
    dz=0.
    dorsal=lo((z-3)/9)*lo((x+27)/30)*lo((86-x)/26)*lo((41-abs(y))/10)
    for finger,width in [(31,4.2),(10,3.4),(-11,3.6),(-31,3.0)]:
        v=(y-finger*(.28+.008*x)-1.8*np.sin(.037*x+finger))
        dz=dz+(.79*bell(v/width)-.19*bell((abs(v)-6)/4))*bell((x-34)/44)
        dz+=1.14*bell((x-72)/10)*bell((y-finger)/7)
    dz*=dorsal
    dz+=1.25*bell((x+10)/9)*bell((y+24)/6)*lo((z-5)/7)
    # Carpal folds roll around the wrist. No high-frequency displacement on end effectors.
    band=lo((abs(z)-8)/6)*lo((30-abs(y))/9)
    for at,depth in [(-15,.28),(-7,.34),(3,.23)]:
        dz-=np.sign(z)*depth*band*bell((x-at-.013*y*y-.057*y)/1.48)
    radius=np.hypot(z,y)
    angle=np.arctan2(z,y)
    # Long compression folds at the elbow side and a shallow double seam in the turnback.
    fabric=lo((radius-38)/7)*lo((-x-82)/30)*lo((x+506)/60)
    fold=(1.35*np.sin(6*angle+.019*x)+.78*np.sin(11*angle-.033*x))*fabric
    for at,twist in [(-114,19),(-161,-17),(-272,27)]:
        ax=x-at+twist*np.cos(angle+.4)
        fold+=(2.32*bell(ax/9)-1.51*bell((ax-11)/8))*fabric
    delta=np.stack((np.zeros_like(x),fold*y/np.maximum(radius,1),dz+fold*z/np.maximum(radius,1)),axis=1)
    delta[x>84]=0.
    delta[(x>18)&(y>37)]=0.
    delta[x<-491]=0.
    # Preserve the weights and apply the identical reference-space correction to every morph.
    if cat=='HomeHand':
        delta[21907:23197]=0
    assert np.max(abs(delta))<6 and np.isfinite(delta).all()
    for k in keys:
        p=table(k.data,'co')
        k.data.foreach_set('co',(p+.001*delta).astype('f').ravel())
        k.value=0
    m.vertices.foreach_set('co',table(keys[0].data,'co').ravel())
    m.update()
    stats=check(m)
    b.context.view_layer.update()
    names=[k.name for k in keys][1:]
    f=folder/(n+'.fbx')
    fbx(o,f,True)
    stats.update(poses=names,sha=hashlib.sha256(f.read_bytes()).hexdigest(),altered=int((np.linalg.norm(delta,axis=1)>.01).sum()),
        maxMM=float(np.linalg.norm(delta,axis=1).max()),group=cat)
    save(folder/(cat+'_Game.blend'))
    o=b.data.objects[n]
    assert [k.name for k in o.data.shape_keys.key_blocks][1:]==names and o.parent.type=='ARMATURE'
    for k in o.data.shape_keys.key_blocks:
        assert np.isfinite(table(k.data,'co')).all()
    # Retain the low-resolution deformation cage and sculpt surface together in the source.
    md=o.modifiers.new('Review surface','SUBSURF')
    md.levels=1
    md.render_levels=1
    save(folder/(cat+'_High.blend'))
    log[n]=stats
