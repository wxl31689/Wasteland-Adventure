"""Read-only Blender fit check. Pass -- WORK DELIVERY OUTPUT.json with new output."""
import bpy as b, sys, json, math, hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree

work,delivery,receipt=map(Path,sys.argv[sys.argv.index('--')+1:])
inputs=json.loads((delivery/'Fittings.json').read_bytes())
src=json.loads((work/'CloseMeasurements.json').read_bytes())
proof={}
for tier in ('Game','High'):
    b.ops.wm.open_mainfile(filepath=str(delivery/(tier+'.blend')),load_ui=False)
    result=proof[tier]={}
    bounds={}
    for kind in ('Range','ColdStore','TapSet'):
        name='SM_CH15_'+kind
        row=inputs[name]
        assert row['anchor']==src[row['host']]['instance']
        m=b.data.objects[name].data
        assert m.materials[-1].name=='Town'
        for node in m.materials[-1].node_tree.nodes:
            if node.type in ('UVMAP','NORMAL_MAP'):assert node.uv_map==m.uv_layers.active.name
            if node.type=='TEX_IMAGE':assert node.image.packed_file
        a,r,s=row['anchor']['world']
        assert r[0]==r[2]==0 and s==[1,1,1]
        transform=Matrix.Rotation(math.radians(r[1]),3,'Z')
        coords=[transform@Vector((v.co.x*100,-v.co.y*100,v.co.z*100))+Vector(a) for v in m.vertices]
        bounds[kind]=[list(map(func,zip(*coords))) for func in (min,max)]
        assert len(m.polygons)==row[tier]['tris']
        if kind=='TapSet':
            bv=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=True)
            def height(x,y):
                hit,normal,face,dist=bv.ray_cast(Vector((x*.01,-y*.01,.89)),Vector((0,0,-1)),1.0)
                assert hit is not None and normal.z>.7,(x,y,hit,normal)
                return round(hit.z*100,3)
            heights=[height(x,y) for x in range(-30,31,3) for y in range(-14,9,2)]
            top=height(-48,0)
            assert abs(top-85)<.01 and min(heights)>65 and max(heights)<68.6,(min(heights),max(heights),top)
            result['basin']=dict(samples=len(heights),min=min(heights),max=max(heights),counter=top)
            # Side shots used to see the wall behind the upper drawer.
            tests=0
            for sign in (-1,1):
                for depth in (-.27,-.1,0,.1,.27):
                    for z in (.64,.71,.79,.81):
                        hit,normal,_,distance=bv.ray_cast(Vector((sign*1.8,depth,z)),Vector((-sign,0,0)),.2)
                        assert hit is not None and sign*normal.x>.95 and distance<.124,(sign,depth,z,hit)
                        tests+=1
            for x in (-.34,-.2,0,.2,.34):
                hit,normal,_,distance=bv.ray_cast(Vector((x,.42,.8)),Vector((0,-1,0)),.12)
                assert hit is not None and normal.y>.95 and distance<.09,(x,hit)
                tests+=1
            mounts=[]
            for x in (-.16,0,.16):
                hit,normal,_,distance=bv.ray_cast(Vector((x,-.28,.875)),Vector((0,0,1)),.07)
                assert hit is not None and .897<hit.z<=.9,(x,hit)
                mounts.append(round(hit.z*100,3))
            result['support']=dict(rays=tests,stemSeats=mounts)
        if kind=='ColdStore':
            # Sweep vertices of each static door (including both handles) around its own hinge.
            door=[(-v.co.y*100,-v.co.x*100) for v in m.vertices if v.co.x<-.345 and v.co.z>.11]
            assert len(door)>300
            stop=max(a[1]+41.8+(y-41.8)*math.cos(math.radians(i))+(41.75-abs(x))*math.sin(math.radians(i))
                     for x,y in door for i in range(91))
            result['doorSweep']=dict(steps=91,verts=len(door),maximumY=stop)
    result['bounds']=bounds
    result['sideClearance']=bounds['ColdStore'][0][0]-bounds['Range'][1][0]
    result['frontClearance']=bounds['TapSet'][0][1]-bounds['ColdStore'][1][1]
    result['openClearance']=bounds['TapSet'][0][1]-result['doorSweep']['maximumY']
    assert result['sideClearance']>4 and result['frontClearance']>49 and result['openClearance']>10,result
    with (delivery/(tier+'.blend')).open('rb') as f:result['blend']=hashlib.file_digest(f,'sha256').hexdigest()
    print('KITCHEN_OK',tier,result,flush=True)
with receipt.open('x') as f:json.dump(proof,f,indent=1)
