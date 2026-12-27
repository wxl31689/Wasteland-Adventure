"""Blender 4.5 background --python Author.py -- path/to/FP08_Right.blend new_output_dir
Produce hand-only FBX. Source mesh and the PR01 prop packages are never saved.
"""
import bpy as b
import json,sys
from pathlib import Path
from mathutils import Vector as V
"""Contact poses for the prologue right hand. Units: centimetres, x forward, y right, z dorsal."""
import numpy as np

def ease(a,b,t):
    t=np.clip((t-a)/(b-a),0,1)
    return t*t*(3-2*t)

def rot(p=0,y=0,r=0):
    a,b,c=np.radians([p,y,r])
    sp,sy,sr=np.sin([a,b,c]);cp,cy,cr=np.cos([a,b,c])
    return np.array([[cp*cy,sr*sp*cy-cr*sy,-cr*sp*cy-sr*sy],
                     [cp*sy,sr*sp*sy+cr*cy,-cr*sp*sy+sr*cy],[sp,-sr*cp,cr*cp]])

fingers=[(9.65,-3.03,7.90),(10.06,-.84,8.47),(9.62,1.34,7.88),(8.53,3.27,6.41)]
CUP=np.array([8.25,0,-6.2])
PHONE=np.array([9.54,0,-3.53])
SLIP=np.array([14.72,-3.32,-5.44])
tilt=rot(-5.8,0,90)
dial=rot(-6,90)
page=rot(-9,50)
# MCP, PIP and DIP directions relative to the back of the hand.
angles={
 'Fan':[(8,16,21),(6,19,24),(10,22,29),(14,30,36)],
 'Cage':[(21,42,62),(21,46,71),(17,39,56),(15,33,49)],
 'Cup':[(32,69,106),(35,75,112),(29,63,99),(22,47,81)],
 'Slide':[(29,61,87),(23,49,67),(17,40,52),(17,33,49)],
 'Paper':[(29,61,87),(23,49,67),(17,40,52),(17,33,49)],
 'Hook':[(32,71,97),(36,77,109),(33,71,103),(28,53,82)],
 'Phone':[(38,88,137),(42,95,149),(37,87,135),(18,62,106)],
}
angles['Tuck']=angles['Paper']
PAGE_AT=np.array([-5.1,-.75,.17])
def labels(basis):
    x,y,z=basis.T
    thumb=(x>4)&(y<-4.55)
    return np.where(thumb,4,np.where(x<8,-1,np.digitize(y,[-1.95,.26,2.43])))
def pose(basis,key,tri):
    q=basis.copy()
    x,y,z=basis.T
    label=labels(basis)
    for i,(k,cy,length) in enumerate(fingers):
        t=(x-k)/length
        mask=(label==i)&(t>-.08)
        u=t[mask]
        # Integrate the joint angle along the phalanx. Smooth the bend over the knuckle.
        steps=np.linspace(-.08,1.12,301)
        theta=np.zeros_like(steps)
        for joint,width,angle in zip([0,.45,.736],[.075,.068,.072],angles[key][i]):
            theta+=(np.radians(angle)-theta)*ease(joint-width,joint+width,steps)
        def integral(v):
            return np.interp(u,steps,np.r_[0,np.cumsum((v[1:]+v[:-1])*.002*length)])
        a=np.interp(u,steps,theta)
        height=z[mask]-.27+.28*u
        q[mask,0]=k-.08*length+integral(np.cos(theta))+height*np.sin(a)
        q[mask,2]=.27-integral(np.sin(theta))+height*np.cos(a)
        spread={'Fan':[-.48,-.13,.17,.32],'Cage':[-.21,0,.04,.12],'Cup':[.09,.05,-.06,-.23],
                'Slide':[.04,0,0,.07],'Tuck':[.04,0,0,.07],'Paper':[.04,0,0,.07],
                'Hook':[.18,.06,-.08,-.33],'Phone':[.25,.08,-.1,-.4]}[key]
        q[mask,1]+=spread[i]*ease(.04,.92,u)
    # Thumb opposition about the thenar pad. Give the web a broad influence falloff.
    links=tri.ravel()
    peer=tri[:,[1,2,0]].ravel()
    n=np.bincount(links,minlength=len(x)).clip(1)
    # Spread the rotation weight, not the rotated coordinates, across the web.
    w=ease(1.7,5.95,x)*ease(2.9,5.29,-y)*ease(1.85,.18,z)
    free=(x>1)&(x<8.6)&(y<-1.8)
    fixed=(x>7.73)&(y<-4.66)
    for _ in range(72):
        w[free]=(.26*w+.74*np.bincount(links,weights=w[peer],minlength=len(x))/n)[free]
        w[fixed]=1.
        w[(x>6.85)&(y>-4.43)]=0.
    base=np.array([3.04,-4.2,-.87])
    pitch,roll,adjust={
        'Fan':(-21,4,[0,-.24,0]),
        'Cage':(-83,-19,[-1.43,-.1,.2]),
        'Cup':(-84,-36,[-.54,.66,-.33]),
        'Hook':(-53,-25,[-.65,1.18,1.86]),
        'Phone':(-49,-29,[.22,1.03,1.98]),
        'Slide':(-28,0,[.6,0,1.16]),
        'Paper':(-43,-22,[3.4,1.38,-.38]),
        'Tuck':(-43,-22,[3.4,1.38,-.38])
    }[key]
    thumb=basis-base
    # Rotate around the digit's long axis to turn the nail out and the pad in.
    axis=np.array([1.,-.154,-.12]);axis/=np.linalg.norm(axis)
    off=basis-np.array([9.54,-6.55,-1.74])
    a=np.radians(-44 if key in ('Cup','Phone','Cage','Hook') else -31)*ease(5.1,9.35,x)
    thumb+=np.cross(axis,off)*np.sin(a[:,None])+(off-np.outer(off@axis,axis))*(np.cos(a[:,None])-1)
    pts=thumb@(rot(0,0,roll)@rot(pitch)).T+base
    pts+=np.outer(ease(3.1,11.45,x),adjust)
    if key in ('Paper','Tuck'):
        shift=[.45,-2.25,-.42] if key=='Tuck' else [.52,-.96,.145]
        pts+=np.outer(ease(4,9.8,x),np.array(shift)@page)
    q+=(pts-basis)*w[:,None]
    root=ease(1.25,3.,x)*ease(9.05,7.4,x)*ease(2.5,4.2,-y)
    for _ in range(7):
        avg=np.stack([np.bincount(links,weights=t[peer],minlength=len(x))/n for t in q.T],1)
        q+=(avg-q)*(.58*root[:,None])
    # Protect the envelope at the contact pads. Feather each correction into the back of the finger.
    if key in ('Cup','Cage'):
        t=(q-CUP)@tilt.T
        r=np.linalg.norm(t[:,:2],axis=1)
        limit=np.interp(t[:,2]+5.65,[0,.94,2.4,6.8,9.5],[3.74,4.15,4.27,4.57,4.625])+.035
        delta=np.clip((limit+.18-r)/.36,0,1)
        t[:,:2]*=(1+np.maximum(.18*delta**2,limit-r)/np.maximum(r,.01))[:,None]
        q=t@tilt+CUP
    if key in ('Phone','Hook'):
        t=(q-PHONE)@dial.T
        hz=.018*t[:,0]**2
        t[:,2]+=hz
        t[:,0]-=.37*ease(3.6,5.0,t[:,0])
        r=np.linalg.norm(t[:,1:],axis=1)
        t[:,1:]*=(1+np.maximum(.09*ease(2.07,1.72,r)**2,1.89-r)/np.maximum(r,.01))[:,None]
        t[:,2]-=hz
        q=t@dial+PHONE
    return q


source,out=map(Path,sys.argv[sys.argv.index('--')+1:])
assert source.is_file() and not out.exists()
b.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
hand=b.data.objects['SK_FP08_Mercer']
rig=hand.parent
sc=b.context.scene
assert sc.unit_settings.system=='METRIC' and sc.unit_settings.scale_length==1
out.mkdir(parents=True)
hand.name='SK_FP09_Mercer'
me=hand.data
keys=me.shape_keys.key_blocks
base=np.empty(len(me.vertices)*3,'f')
keys['Basis'].data.foreach_get('co',base)
base=base.reshape(-1,3)*[100,-100,100]
tri=np.empty(len(me.loop_triangles)*3,'i')
me.loop_triangles.foreach_get('vertices',tri)
tri=tri.reshape(-1,3)
assert len(tri)==53574 and len(me.uv_layers)>0
# Seat the button and its four holes against the curved cuff.
button=(base[:,0]<-4.6)&(base[:,0]>-6.1)&(base[:,2]>3.76)
for key in keys:
    key.value=0
    for i in np.flatnonzero(button):
        key.data[int(i)].co.z-=.00155
base[button,2]-=.155
for i in np.flatnonzero(button):
    me.vertices[int(i)].co.z=float(base[i,2]*.01)
for name in angles:
    points=pose(base,name,tri)
    assert np.isfinite(points).all()
    k=keys.get(name) or hand.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',(points*[.01,-.01,.01]).astype('f').ravel())
me.update()
b.ops.object.select_all(action='DESELECT')
hand.select_set(True);rig.select_set(True)
b.context.view_layer.objects.active=hand
assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(out/'SK_FP09_Mercer.fbx'),use_selection=True,
    object_types={'ARMATURE','MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',
    axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',use_mesh_modifiers=False,bake_anim=False,
    embed_textures=False,colors_type='SRGB',add_leaf_bones=False,path_mode='STRIP')
keys['Relax'].value=1
b.ops.wm.save_as_mainfile(filepath=str(out/'FP09_Right.blend'),compress=True)
b.ops.wm.open_mainfile(filepath=str(out/'FP09_Right.blend'),load_ui=False)
hand=b.data.objects['SK_FP09_Mercer']
keys=hand.data.shape_keys.key_blocks
print('FP09',b.app.version_string,keys.keys(),flush=True)
assert set(keys.keys())==set(angles)|{'Relax','Write','Basis'}
sc=b.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True
sc.render.resolution_x=880;sc.render.resolution_y=640;sc.render.resolution_percentage=100
for label,loc in [('Cup',(.29,.17,.31)),('Paper',(.38,.23,-.035)),('Phone',(.37,.24,.048))]:
    for k in keys:k.value=float(k.name==label)
    sc.camera.location=loc
    sc.camera.rotation_euler=(V((.061,0,-.025))-sc.camera.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(out/(label+'.png'))
    b.ops.render.render(write_still=True)
print('FP09 OK')
