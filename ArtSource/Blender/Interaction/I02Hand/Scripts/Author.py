"""Build a new I02 right hand in an empty destination. No changes to FP09.
blender -b --factory-startup --python-exit-code 17 --python Author.py -- FP09_Right.blend NEW_FOLDER
"""
from pathlib import Path
import sys
import hashlib
import math
import bpy as b
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Skin import FINGERS, uv, paint, fade, bell, venous

KEYS = ['Basis','Relax','Hook','Phone']
NAME = 'SK_FP10_Mercer'
N = 21907
TAU = math.tau


def inputs(source):
    expected = '28b8a3973bab64edaefcf9a9e4a533fdea71c7ac905bb0f1296795e65c0b5c10'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == expected
    b.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
    me = b.data.objects['SK_FP09_Mercer'].data
    assert len(me.vertices)==26819
    result = np.empty((len(KEYS),len(me.vertices)*3),'f')
    for i,name in enumerate(KEYS):
        me.shape_keys.key_blocks[name].data.foreach_get('co',result[i])
    me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles)*3,'i')
    me.loop_triangles.foreach_get('vertices',tri)
    tri = tri.reshape(-1,3)
    skin = tri[(tri<N).all(1)]
    assert len(skin)==43810 and not np.any((tri<N).any(1) & (tri>=N).any(1))
    # Discard FP09's sleeve, buttons and nails. Rebuild these from scratch.
    b.ops.wm.read_factory_settings(use_empty=True)
    return result.reshape(len(KEYS),-1,3)[:,:N]*[100,-100,100],skin


def unit(arr):
    return arr/np.maximum(np.linalg.norm(arr,axis=-1,keepdims=True),1.e-12)


def outward(p,tri):
    a,b1,c = p[tri].transpose(1,0,2)
    face = np.cross(c-a,b1-a)  # handedness changed in wrist space
    result = np.zeros_like(p)
    for i in range(3):
        np.add.at(result,tri[:,i],face)
    return unit(result)


def clean(keys,tri):
    # Unfold the old hard splits at webbing and roll inner creases.
    base = keys[0]
    x,y,z = base.T
    i = tri.ravel()
    j = tri[:,[1,2,0]].ravel()
    degree = np.bincount(i)[:,None]
    def average(p):
        return np.stack([np.bincount(i,weights=c[j]) for c in p.T],1)/degree
    web = (fade(7.,8.12,x)*fade(11.8,10.21,x)*bell((y-2.39)/.66))
    thumb = fade(3.,4.93,x)*fade(8.6,6.87,x)*bell((y+4.22)/.86)
    smooth = np.maximum(web,thumb)
    for key in keys[1:]:
        # Vertices departing from their own phalanx inherit the local offset.
        w = fade(10.,11.,x)*fade(1.95,2.22,y)*fade(2.8,2.5,y)
        for _ in range(12):
            delta = key-base
            key += (average(delta)-delta)*(.82*w[:,None])
        for _ in range(22):
            key += (average(key)-key)*(.75*smooth[:,None])
    return keys


def fair(keys,tri,original):
    # Redistribute the original pinches between fingers. Smooth across
    # mesh neighbours only; never blend between adjacent finger surfaces.
    x,y,z = original[0].T
    i = tri.ravel()
    j = tri[:,[1,2,0]].ravel()
    degree = np.bincount(i)[:,None]
    def average(p):
        return np.stack([np.bincount(i,weights=c[j]) for c in p.T],1)/degree
    web = fade(7.,8.12,x)*fade(11.8,10.21,x)*bell((y-2.4)/.73)
    thumb = fade(2.4,4.92,x)*fade(9.2,7.1,x)*fade(-2.,-3.46,y)*fade(-6.1,-5.15,y)
    ring = fade(9.7,11.,x)*fade(1.45,2.19,y)*fade(3.,2.49,y)
    folds = fade(9.1,11.25,x)*fade(-.15,-.55,z)*fade(17.3,15.4,x)
    for index,key in enumerate(keys[1:],1):
        pressure = np.maximum(thumb,web*.27)
        if index==1:
            pressure *= .38
        pressure = np.maximum(pressure,np.maximum(.28*ring,.17*folds))
        for step in range(120):
            alpha = np.clip(pressure*120-step,0,1)[:,None]
            key += (average(key)-key)*(.8*alpha)
        if index>=2:
            centre = np.array([9.54,-3.53])
            rz = key[:,[0,2]]-centre
            prev = original[index][:,[0,2]]-centre
            r0 = np.linalg.norm(prev,axis=1)
            r1 = np.linalg.norm(rz,axis=1)
            w = fade(2.52,2.12,r0)
            key[:,[0,2]] += unit(rz)*((r0-r1)*w)[:,None]
    return keys


def sculpt(keys,tri):
    x,y,z = keys[0].T
    nx,ny,nz = outward(keys[0],tri).T
    top = fade(.13,.86,nz)
    palm = fade(-.08,-.88,nz)
    # Dorsal tendons taper along the metacarpals. Vessels use the same
    # interpolation as the pigment layer and have a much shallower profile.
    lift = top*(.055*venous(x,y)+.102*bell((x-.6)/.93)*bell((y-2.1)/.62))
    lift -= top*(.135*bell((x-3.4)/3.2)*bell((y+.7)/2.53))
    lift += palm*(.12*bell((x-3.9)/2.15)*bell((y+2.5)/1.78)
                  +.09*bell((x-3.55)/2.48)*bell((y-2.47)/1.6))
    lift -= palm*.043*bell((x-.12-.047*y*y)/.18)
    for i,(root,cy,length,r,tilt) in enumerate(FINGERS):
        d = x-root
        side = (y-cy-tilt*d)/r
        s = d/length
        band = bell((side/1.07)**4)*fade(-.93,.42,d)
        line = cy*(.45+.55*x/root)+.055*np.sin(1.2*x+i)
        tendon = bell((x-5.3)/3.8)*fade(-1,2,x)
        lift += top*tendon*(.056*bell((y-line)/.42)-.024*bell((y-line-.54)/.27))
        # Vary joint height, phalanx girth and the terminal tuft independently.
        lift += top*bell(side/.73)*bell((d+.26)/.72)*[.075,.128,.072,.035][i]
        lift -= band*(.035+.092*bell((s-.237)/.157)+.093*bell((s-.60)/.107)
                      +.068*bell((s-.816)/.064))*(1-.79*abs(nx))
        for mark,w in [(.455,.074),(.739,.061)]:
            delta = d-mark*length+.09*side**2
            lift += band*((.065+top*w)*bell(delta/.45)
                          -.053*top*bell((delta-.36)/.122)
                          -.034*top*bell((delta+.27)/.128)
                          -.075*palm*bell(delta/.187))
        # Shallow lateral nail folds on both sides of the nail bed.
        lift += band*top*bell((s-.88)/.083)*(.047*bell((abs(side)-.55)/.142)-.034*bell(side/.46))
    thumb = fade(-3.81,-5.64,y)
    lift += thumb*(.104*bell((x-5.96)/.86)+.083*bell((x-8.59)/.51)
                   -.126*bell((x-7.24)/.82)-.114*bell((x-9.38)/.53)
                   -.065*bell((x-10.4)/.94))
    lift += .115*bell((y+3.37)/.56)*bell((x-3.8)/1.85)*fade(-.25,.62,nz)
    poses = []
    for pose in keys:
        distance = np.hypot(pose[:,0]-9.54,pose[:,2]+3.53)
        protect = fade(2.12,2.76,distance)
        poses.append(pose+outward(pose,tri)*(lift*protect)[:,None])
    return np.array(poses)


class Model:
    def __init__(self):
        self.chunks = []
        self.faces = []
        self.uvs = []
        self.count = 0

    def add(self,coords,faces,loops):
        points = np.array(coords)
        if points.ndim==2:
            points = np.broadcast_to(points,(len(KEYS),*points.shape))
        assert len(faces)==len(loops) and points.shape[0]==len(KEYS)
        self.chunks.append(points)
        self.faces.extend([tuple(self.count+int(idx) for idx in face) for face in faces])
        self.uvs.extend(loops)
        self.count += points.shape[1]

    def body(self,keys,tri):
        p = keys[0]
        normal = outward(p,tri)
        q = p+.077*normal
        a,b1,c = p[tri].transpose(1,0,2)
        n = np.cross(c-a,b1-a)
        loops = []
        for face,t in zip(tri,n):
            tile = 'back' if t[2]>=0 else 'palm'
            loops.append([uv(tile,(q[k,0]+7.25)/26.5,(q[k,1]+8.15)/13.1) for k in face])
        self.add(keys,tri,loops)


def nails(model,poses,tri):
    # Project a squared, rounded nail bed; carry its barycentric binding
    # through all three morphs. Embed the underside inside the fingertip.
    surface = BVHTree.FromPolygons(poses[0].tolist(),tri.tolist(),all_triangles=True)
    normals = np.stack([outward(p,tri) for p in poses])
    for digit in range(5):
        if digit<4:
            k,cy,length,r,tilt = FINGERS[digit]
            cx = k+length*.881
            centre = np.array([cx,cy+tilt*(cx-k),0])
            along,across = np.array([1,tilt,0])*.641*r,np.array([-tilt,1,0])*.513*r
            axis = np.array([0,0,1.])
        else:
            centre = np.array([10.255,-6.64,-1.81])
            along,across = np.array([.749,-.06,-.041]),np.array([0,.356,.934])*.692
            axis = np.array([0,-.934,.356])
        pts,tex,faces = [],[],[]

        def bind(u,v,depth):
            point = centre+along*u+across*v
            hit,_,face,_ = surface.ray_cast(Vector(point+axis*2.1),Vector(-axis),3)
            assert hit is not None,(digit,u,v,point)
            ids = tri[face]
            a,b1,c = poses[0,ids]
            i,j = np.linalg.lstsq(np.stack([b1-a,c-a],1),np.array(hit)-a,rcond=None)[0]
            weights = np.array([1-i-j,i,j])
            loc = np.einsum('ijk,j->ik',poses[:,ids],weights)
            n = unit(np.einsum('ijk,j->ik',normals[:,ids],weights))
            pts.append(loc+n*depth)
            tex.append(uv('nail',.5+.49*u,.5+.49*v))
        bind(0,0,.052)
        steps = 32
        for row,(radius,depth) in enumerate([(.22,.051),(.46,.050),(.69,.044),(.85,.040),
                                             (.955,.033),(1,.016),(.995,-.037),(.60,-.046)]):
            for k1 in range(steps):
                a = k1*TAU/steps
                u,v = [radius*math.copysign(abs(w)**.65,w) for w in (math.cos(a),math.sin(a))]
                bind(u,v*(1-.072*u*u+.055*u),depth)
                m = 1+row*steps+k1
                n = 1+row*steps+(k1+1)%steps
                faces.append((0,m,n) if not row else (m-steps,m,n,n-steps))
        bind(0,0,-.043)
        end = len(pts)-1
        for j in range(steps):
            faces.append((end,end-steps+(j+1)%steps,end-steps+j))
        model.add(np.stack(pts,1),faces,[[tex[i] for i in f] for f in faces])


def band_mesh(model,sections,steps,position,tile='cloth',repeat=1):
    pts,faces,loops = [],[],[]
    for row,param in enumerate(sections):
        pts.extend(position(param,i*TAU/steps) for i in range(steps))
        if row==0:
            continue
        u0,u1 = (row-1)/(len(sections)-1),row/(len(sections)-1)
        for i in range(steps):
            v0,v1 = (i*repeat%steps)/steps,((i*repeat%steps)+repeat)/steps
            m,n = row*steps+i,row*steps+(i+1)%steps
            faces.append((m-steps,m,n,n-steps))
            loops.append([uv(tile,s,t) for s,t in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]])
    # Close the ring, including the unseen inner return of the sleeve.
    for i in range(steps):
        m,n = len(pts)-steps+i,len(pts)-steps+(i+1)%steps
        faces.append((m,i,(i+1)%steps,n))
        loops.append([uv('trim',s,t) for s,t in [(0,0),(1,0),(1,1),(0,1)]])
    model.add(pts,faces,loops)


def ellipsoid(model,centre,axes,tile,steps=12,rows=6):
    pts,faces = [[0,0,-1]], []
    for j in range(1,rows):
        t = math.pi*(j/rows-.5)
        for i in range(steps):
            a = TAU*i/steps
            pts.append([math.cos(a)*math.cos(t),math.sin(a)*math.cos(t),math.sin(t)])
            m,n = (j-1)*steps+i+1,(j-1)*steps+(i+1)%steps+1
            faces.append((0,n,m) if j==1 else (m-steps,n-steps,n,m))
    end = len(pts)
    pts.append([0,0,1])
    for k in range(steps):
        faces.append((end,end-steps+k,end-steps+(k+1)%steps))
    loops = [[uv(tile,.5+.49*pts[i][0],.5+.49*pts[i][1]) for i in face] for face in faces]
    model.add(np.array(pts)@np.array(axes)+centre,faces,loops)


def tailor(model):
    # Asymmetric folds, fullness gathered into the cuff, then a narrow
    # double turn-back. The shirt opening follows the flattened wrist.
    def sleeve(seg,a):
        x,scale = seg
        f = fade(-38.,-11.,x)
        ease = fade(-8.1,-10.1,x)
        near = fade(-23,-10,x)
        cloth = (.19*math.sin(5*a+.16*x)+.21*math.sin(3*a+.1*x)+.1*math.sin(9*a-.12*x))
        cloth += near*(.22*math.sin(10*a+.39*x)+.14*math.sin(14*a-.25*x))
        for d,t,amp in [(-11.7,.58,.51),(-16.1,2.41,.63),(-20.,3.8,.54),(-25.1,4.4,.38)]:
            q = x-d+1.64*math.cos(a+t)+.68*math.sin(a*2+t)
            cloth += amp*(bell(q/.99)-.59*bell((q+1.15)/.60))
        width = 5.92-1.56*f+.44*near
        height = 5.44-1.87*f+.50*near
        y = (4.06*(1-ease)+(width+cloth)*ease)*math.cos(a)
        z = (3.11*(1-ease)+(height+cloth)*ease)*math.sin(a)
        return [x+.10*math.sin(2*a),y*scale,z*scale]
    rows = [(x,1) for x in np.r_[np.linspace(-52,-25,11),np.linspace(-24.5,-8,45)]]
    band_mesh(model,rows+[(-7.94,.972),(-8,.915),(-24,.745),(-52,.78)],64,sleeve,repeat=4)

    def cuff(seg,a):
        x,r = seg
        reach = (x+8.55)/6.58
        point = x+.206*math.cos(a+.62)+.082*math.sin(3*a-.6)
        lap = fade(.80,1.02,a)*fade(2.26,2.13,a)
        pleat = .04*math.cos(a*4-.152*x)+.05*math.sin(3*a+.024*x)+.064*lap
        pleat -= .06*bell((x+3.11)/.94)*math.sin(4*a)
        y = .035+(4.29-.72*reach+pleat+r)*math.cos(a)
        z = .010+(3.38-.75*reach+pleat+r)*math.sin(a)
        return np.array([point,y,z])
    rows = [(-8.49,-.12),(-8.55,-.038),(-8.46,.024),(-8.33,.031),(-8.22,.006),
            (-8.12,-.016),(-7.97,.008),(-7.62,.035),(-6.9,.026),(-5.82,0),
            (-4.71,0),(-3.69,.01),(-2.83,.016),(-2.56,.0),(-2.45,-.025),
            (-2.37,.003),(-2.21,.029),(-2.05,.019),(-1.99,-.04),(-2.03,-.15),
            (-2.14,-.24),(-2.47,-.29),(-4.9,-.301),(-8.4,-.31)]
    band_mesh(model,rows,96,cuff,repeat=4)
    for x in [-8.14,-2.43]:
        for i in range(78):
            a = TAU*(i+.5)/78
            pos = cuff((x,.005),a)
            v = cuff((x,.005),a+.027)-pos
            ellipsoid(model,pos,[v,[.016,0,0],[0,.018*math.cos(a),.018*math.sin(a)]],'thread',6,4)
    # Lapped cuff seam, buttonhole, dark horn button and cross stitches.
    for i in range(23):
        x = -8.24+i*.255
        ellipsoid(model,cuff((x,.021),2.146),
                  [[.098,0,-.01],[0,.025,0],[0,0,.021]],'thread',6,4)
    c = cuff((-5.14,.09),1.236)
    z = unit(np.array([.116,.278,.961]))
    x = unit(np.cross([0,1,0],z))
    y = unit(np.cross(z,x))
    ellipsoid(model,c-.034*z,[.96*x,.107*y,.054*z],'trim',24)
    ellipsoid(model,c+.04*z,[.622*x,.622*y,.129*z],'button',36,10)
    ring = [(.558+.076*math.cos(q),.112+.065*math.sin(q)) for q in np.arange(10)*TAU/10]
    band_mesh(model,ring,36,lambda s,a:c+s[0]*(math.cos(a)*x+math.sin(a)*y)+s[1]*z,'button')
    for i in (-1,1):
        for j in (-1,1):
            ellipsoid(model,c+.148*(i*x+j*y)+.157*z,[.076*x,.076*y,.016*z],'trim')
        ellipsoid(model,c+.184*z,[.185*(x+i*y),.023*(x-i*y),.027*z],'thread')


def object_mesh(model):
    data = b.data.meshes.new(NAME)
    coords = np.concatenate(model.chunks,axis=1)*[.01,-.01,.01]
    assert np.isfinite(coords).all()
    data.from_pydata(coords[0].tolist(),[],model.faces)
    layer = data.uv_layers.new(name='TangentUV')
    loops = np.array([u for face in model.uvs for u in face],'f')
    assert np.isfinite(loops).all() and loops.min()>0 and loops.max()<1,(loops.min(),loops.max())
    layer.data.foreach_set('uv',loops.ravel())
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(data)
    bm.free()
    assert not data.validate()
    # Edge-on UV triangles get a local tangent patch, retaining the centre texel.
    uvs = data.uv_layers.active.data
    fixes = 0
    for poly in data.polygons:
        poly.use_smooth = True
        a,c,d = [uvs[i].uv for i in poly.loop_indices]
        if abs((c-a).cross(d-a))<1.e-10:
            mid = (a+c+d)/3
            a[:],c[:],d[:] = mid[:],(mid.x+.0003,mid.y),(mid.x,mid.y+.0003)
            fixes += 1
    print('FP10 tangent patches',fixes,flush=True)
    buf = np.empty(model.count*3,'f')
    data.vertices.foreach_get('co',buf)
    assert np.allclose(buf,coords[0].ravel(),atol=1.e-7)
    data.update()
    hand = b.data.objects.new(NAME,data)
    b.context.collection.objects.link(hand)
    for name,arr in zip(KEYS,coords):
        key = hand.shape_key_add(name=name,from_mix=False)
        key.data.foreach_set('co',arr.astype('f').ravel())
        key.value = 0
    b.ops.object.armature_add()
    arm = b.context.object
    arm.name = 'Armature'
    arm.data.bones[0].name = 'wrist_r'
    hand.parent = arm
    hand.vertex_groups.new(name='wrist_r').add(list(range(model.count)),1.,'REPLACE')
    hand.modifiers.new('Wrist','ARMATURE').object = arm
    return hand,arm


def shader(out):
    mat = b.data.materials.new('M_FP10_Mercer')
    mat.use_nodes = True
    nodes,link = mat.node_tree.nodes,mat.node_tree.links.new
    bs = nodes.get('Principled BSDF')
    def texture(key,y):
        n = nodes.new('ShaderNodeTexImage')
        n.location = (-950,y)
        n.image = b.data.images.load(str(out/('T_FP10_'+key+'.png')))
        n.image.colorspace_settings.name = 'sRGB' if key=='BaseColor' else 'Non-Color'
        n.image.pack()
        return n.outputs[0]
    link(texture('BaseColor',520),bs.inputs['Base Color'])
    split = nodes.new('ShaderNodeSeparateColor')
    split.location = (-480,150)
    link(texture('ORM',155),split.inputs[0])
    link(split.outputs[1],bs.inputs['Roughness'])
    normal = nodes.new('ShaderNodeNormalMap')
    normal.location = (-450,-280)
    flip = nodes.new('ShaderNodeRGBCurve')
    flip.location = (-680,-280)
    flip.mapping.curves[1].points[0].location = (0,1)
    flip.mapping.curves[1].points[-1].location = (1,0)
    flip.mapping.update()
    link(texture('Normal',-245),flip.inputs['Color'])
    link(flip.outputs['Color'],normal.inputs['Color'])
    link(normal.outputs['Normal'],bs.inputs['Normal'])
    return mat


def studio(sc):
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 24
    sc.cycles.use_denoising = True
    sc.render.resolution_x = 1120
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.world = b.data.worlds.new('Slate')
    sc.world.color = (.083,.098,.124)
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    for pos,power,width,color in [
        ((.12,.225,.331),3.18,.273,(1,.906,.823)),
        ((.03,-.28,.13),3.8,.22,(.741,.872,1)),
        ((.36,.156,-.07),.84,.27,(1,.82,.68))]:
        b.ops.object.light_add(type='AREA',location=pos)
        lamp = b.context.object
        lamp.rotation_euler = (Vector((.056,0,-.018))-lamp.location).to_track_quat('-Z','Y').to_euler()
        lamp.data.energy,lamp.data.size,lamp.data.color = power,width,color
    b.ops.object.camera_add()
    sc.camera = b.context.object
    sc.camera.data.clip_start = .005
    sc.camera.data.lens = 59


def view(sc,hand,name,pos,at):
    for key in hand.data.shape_keys.key_blocks:
        key.value = float(name==key.name)
    sc.camera.location = pos
    sc.camera.rotation_euler = (Vector(at)-sc.camera.location).to_track_quat('-Z','Y').to_euler()
    b.context.view_layer.update()


def inspect(file):
    b.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    hand = b.data.objects[NAME]
    me = hand.data
    assert list(me.shape_keys.key_blocks.keys())==KEYS
    assert len(hand.material_slots)==1 and len(me.uv_layers)==1
    assert all(i.packed_file for i in b.data.images if i.name.startswith('T_FP10_'))
    assert hand.parent.type=='ARMATURE' and hand.vertex_groups['wrist_r']
    assert b.context.scene.unit_settings.scale_length==1
    bm = bmesh.new()
    bm.from_mesh(me)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert bm.calc_volume(signed=True)>0
    bm.free()
    print('FP10 reopened',file.name,len(me.vertices),len(me.polygons),flush=True)
    return hand


def main(source,out):
    if out.exists():
        raise FileExistsError(out)
    base,tri = inputs(source)
    out.mkdir(parents=True)
    sc = b.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1
    model = Model()
    shaped = fair(sculpt(clean(base.copy(),tri),tri),tri,base)
    model.body(shaped,tri)
    nails(model,shaped,tri)
    tailor(model)
    hand,arm = object_mesh(model)
    print('FP10 atlas',b.app.version_string,flush=True)
    paint(out)
    hand.data.materials.append(shader(out))
    b.ops.object.select_all(action='DESELECT')
    hand.select_set(True)
    arm.select_set(True)
    b.context.view_layer.objects.active = hand
    assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(out/(NAME+'.fbx')),use_selection=True,
        object_types={'ARMATURE','MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',
        axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',use_mesh_modifiers=False,bake_anim=False,
        embed_textures=False,colors_type='SRGB',add_leaf_bones=False,path_mode='STRIP')
    studio(sc)
    shots = [('Grip','Phone',(.364,.255,.126),(.051,0,-.023)),
             ('Reach','Relax',(.298,.246,.311),(.055,0,-.009)),
             ('Turn','Hook',(.196,-.255,.256),(.061,0,-.018))]
    view(sc,hand,*shots[1][1:])
    b.ops.object.select_all(action='DESELECT')
    hand.select_set(True)
    b.context.view_layer.objects.active = hand
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space = area.spaces.active
                space.overlay.show_overlays = False
                space.shading.color_type = 'TEXTURE'
                space.region_3d.view_distance = .33
                space.region_3d.view_location = (.042,0,-.017)
                space.region_3d.view_rotation = sc.camera.rotation_euler.to_quaternion()
    game,high = out/'FP10_Game.blend',out/'FP10_High.blend'
    b.ops.wm.save_as_mainfile(filepath=str(game),compress=True)
    sub = hand.modifiers.new('Surface polish','SUBSURF')
    sub.levels,sub.render_levels = 1,2
    b.ops.wm.save_as_mainfile(filepath=str(high),compress=True)
    assert inspect(high).modifiers[-1].type=='SUBSURF'
    hand = inspect(game)
    sc = b.context.scene
    for label,pose,pos,at in shots:
        view(sc,hand,pose,pos,at)
        sc.render.filepath = str(out/(label+'.png'))
        b.ops.render.render(write_still=True)
    print('FP10 COMPLETE',flush=True)


if __name__=='__main__':
    main(*map(Path,sys.argv[sys.argv.index('--')+1:]))
