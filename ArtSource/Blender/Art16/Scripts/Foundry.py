"""Local fabrication in cm. Keep contact faces and anchors separate from dress geometry."""
import bpy as b,bmesh,math,numpy as np
from mathutils import Matrix,Vector
from math import sin,cos,pi
from pathlib import Path
import json,random,hashlib
def coords(m):
    buf=np.empty(3*len(m.vertices),'f')
    m.vertices.foreach_get('co',buf)
    return buf.reshape(-1,3)

def mat(name):
    k='CH16_'+name
    shader=b.data.materials.get(k)
    if not shader:
        shader=b.data.materials.new(k)
        shader.use_nodes=True
        if name.startswith('Base'):return shader
        info=json.loads(Path(__file__).with_name('Palette.json').read_bytes())[name]
        col=tuple(info[:3])+(1.,)
        shader.diffuse_color=col
        nt=shader.node_tree
        p=nt.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=col
        p.inputs['Roughness'].default_value=info[3]
        p.inputs['Metallic'].default_value=info[4]
        if len(info)>5:
            tex=nt.nodes.new('ShaderNodeTexImage')
            tex.image=b.data.images.load(str(Path(__file__).resolve().parents[1]/'Textures'/('T_CH16_'+info[5]+'.png')),check_existing=True)
            tex.image.pack()
            tex.location=(-420,100)
            nt.links.new(tex.outputs[0],p.inputs['Base Color'])
            if info[5]=='Oak':
                bump=nt.nodes.new('ShaderNodeBump')
                bump.inputs['Strength'].default_value=.32
                bump.inputs['Distance'].default_value=.00055
                nt.links.new(tex.outputs[0],bump.inputs['Height'])
                nt.links.new(bump.outputs[0],p.inputs['Normal'])
    return shader

def refine(o,n,row):
    if row['method'].startswith('Mask'):return
    mod=o.modifiers.new('Finishing pass','BEVEL')
    mod.width=.00026 if 'PR01' in n or 'FP' in n else .0013
    mod.segments=3
    mod.limit_method='ANGLE'
    mod.angle_limit=.76
    mod.harden_normals=True
    mod.use_clamp_overlap=True

def rebuild(m,n,r,seed):
    rng=random.Random(seed)
    original=coords(m).copy()
    k=n.removesuffix('_Detail').split('_')[-1]
    mask=k in ('Letters','Ink','Contact','Glow','Film','Pane','Glass','Type','Print','Tread')
    cloth=k in ('Cloth','Curtain','Towel','Sofa','QuiltRack','Runner','Rug','Hamper','PrivacyScreen','EntryRug','KitchenMat','ReceptionMat')
    organic=k in ('Leaves','Bark','Sedge','Spurs','Reeds')
    stone=k in ('Lime','Stone','Terrazzo','Ceramic') or n.startswith(('SM_CH06','SM_CH_W01'))
    paper=k in ('Receipt','PickupSlip','DutyLedger','Notes','Notice','CaseFolders','CounterFiles')
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.normal_update()
    count=len(bm.faces)
    trims=0
    # A scored stone edge, softened metal hems and turned timber have distinct radii.
    width=.0026 if stone else .00072 if k in ('Steel','Iron','Patina','Nickel') else .00145
    if n in ('SM_Campus_Main_Lime','SM_Campus_Main_Terrazzo','SM_Campus_Workshop_Terrazzo'):
        # These facades already have rolled trim. Resample the long faces for
        # weathering instead of beveling the edge of a bevel at building scale.
        edges=[e for e in bm.edges if e.calc_length()>2.1]
        if edges:bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
        trims=len(edges)
    elif mask or paper or cloth or organic:
        long=.56 if mask else .31 if cloth else .16 if paper else .58
        if paper:long=.032
        edges=[e for e in bm.edges if e.calc_length()>long]
        if edges and len(edges)<29000:
            bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
            trims=len(edges)
    else:
        # Select only isolated long edges with space for a roll on both sides.
        sharp=[e for e in bm.edges if e.is_manifold and e.calc_length()>max(.045,12*width)
               and .91<e.calc_face_angle()<1.91 and all(min(x.calc_length() for x in v.link_edges)>width*4.5 for v in e.verts)]
        if len(sharp)>1650:sharp=rng.sample(sharp,1650)
        if sharp:
            bmesh.ops.bevel(bm,geom=sharp,offset=width,segments=2,profile=.53,affect='EDGES',clamp_overlap=True)
            trims=len(sharp)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.normal_update()
    bm.to_mesh(m)
    bm.free()
    m.update()
    p=coords(m).astype(float)
    lo,hi=p.min(0),p.max(0)
    x,y,z=p.T
    th=seed%173
    result='Reprofiled joinery'
    if mask:
        # Preserve every decal within its host plane. Local inks retain contact depth.
        major,minor,normal=np.argsort(hi-lo)[::-1]
        w=p[:,major]-lo[major]
        spread=hi[major]-lo[major]
        p[:,major]+=min(.0011,spread*.004)*np.sin(w*29+th)*np.sin(np.pi*w/max(.001,spread))
        result='Mask contours and letter spacing'
    elif paper:
        if k in ('PickupSlip','Receipt'):
            free=np.clip((x+.02)/.09,0,1)
            z+=free**2*(.003*(.5+.5*np.sin(42*y))+.0019*np.sin(93*x)**2)
            z+=.0007*np.exp(-((x-.014)/.0026)**2)
        else:z+=.0016*(.5+.5*np.sin(34*x+6*y))**3
        result='Crease and curled free edge'
    elif cloth:
        a=np.clip((z-lo[2])/.1,0,1)
        folds=np.sin(42*x+3*z+th)+.53*np.sin(83*x-4*z)
        if k in ('Runner','Rug','EntryRug','KitchenMat','ReceptionMat'):
            z+=.0026*(.5+.5*np.sin(13*x+8*y))**3
        else:
            y+=a*.006*folds
            x+=.0035*a*np.cos(z*15+7*y)
            z+=.0027*a*np.cos(18*x+18*y)
        result='Woven drape, compressed seams'
    elif organic:
        height=np.clip((z-lo[2])/max(.02,hi[2]-lo[2]),0,1)
        force=.038 if k=='Bark' else .074
        x+=force*np.sin(z*1.8+y)*height
        y+=force*.78*np.sin(z*2.4+x)*height
        if k=='Leaves':z+=.023*np.sin(x*4.4+y*3)
        result='Asymmetric bough and canopy silhouette'
    else:
        # Broad differential pressure, never along the contact plane of a tagged object.
        sx,sy,sz=np.maximum(.001,hi-lo)
        if stone:
            dx=.0023*np.sin(3.1*y+6*z+th)*np.cos(12.1*z+2*x)
            dy=.0028*np.cos(4.2*x-3*z+th)*np.sin(9.4*z-8*y)
            result='Stone arris and rain erosion'
        elif k in ('Steel','Iron','Patina','Nickel','Rubber'):
            dx=.00094*np.cos(8*z+6*x)*np.sin(y*9+th)
            dy=.00142*np.sin(x*3+z*12+th)
            result='Rolled steel and stress bends'
        else:
            dx=.0012*np.cos(y*8+z*4+th)
            dy=.00175*np.sin(6*x+3*z+th)
        if 'Phone' in n or 'FP' in n or k in ('FountainPen','Falling','DutyLedger','CandleBox','EighthCandle'):
            dx*=.14
            dy*=.14
        x+=dx*np.clip((z-lo[2])/.06,.02,1)
        y+=dy*np.clip((z-lo[2])/.06,.02,1)
    m.vertices.foreach_set('co',p.astype('f').ravel())
    m.update()
    return dict(method=result,rolled=trims,sourceFaces=count)

def model(o,n,r):
    m=o.data
    # Material index maps to the original component override, not the FBX order.
    for i in range(len(m.materials)):m.materials[i]=mat('Base'+str(i))
    if not m.materials:m.materials.append(mat('Base0'))
    seed=int(hashlib.sha256(n.encode()).hexdigest()[:8],16)
    extra={}
    if r['reference'] and n.startswith(('SM_CH_PR','SM_FP','SM_CH15_','SM_CH14_','SM_CH06_')) or n=='SM_I03_Receipt':
        from Joinery import assemble
        extra=assemble(o,n,r,mat)
    if not extra.get('fresh'):
        row=rebuild(o.data,n,r,seed)
        if extra:row.update(extra)
    else:row=extra
    m=o.data
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    # Collapse sub-micron seams before writing the centimetre FBX. These edges
    # can otherwise round to the same point when the editor builds the LOD.
    if n in ('SM_CH_Beam','SM_CH_Evidence','SM_CH_LeafA','SM_CH_LeafB','SM_Campus_Basement_Terrazzo',
             'SM_Campus_Ground_Moss','SM_Campus_Lobby_Terrazzo','SM_Campus_Main_Lime',
             'SM_Campus_Main_Terrazzo','SM_Campus_Workshop_Terrazzo'):
        before=len(bm.faces)
        bmesh.ops.dissolve_degenerate(bm,dist=.0000016,edges=list(bm.edges))
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        row['collapsed']=before-len(bm.faces)
        bad=[f for f in bm.faces if f.calc_area()<max(5.e-12,.00000036*max(e.calc_length() for e in f.edges))]
    else:bad=[f for f in bm.faces if f.calc_area()<1.e-12]
    if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
    bm.normal_update()
    bm.to_mesh(m)
    bm.free()
    m.update()
    row['culled']=len(bad)
    row['slots']=[q.name.removeprefix('CH16_') for q in m.materials]
    return row
