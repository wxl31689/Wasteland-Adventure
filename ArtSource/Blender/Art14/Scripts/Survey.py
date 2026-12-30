"""UE 5.9 • read-only survey of live level geometry before art replacement."""
import unreal as u
from pathlib import Path
import hashlib,json

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
work=root/'Saved/Verification/Art14'
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
scenes={'Home':'Prologue/Rooms02/L_PR02_MercerHome','Station':'Prologue/Rooms02/L_PR02_CedarHollowPD','Campus':'Asylum/L_Asylum_Arrival_01'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def v(o):return [round(x,5) for x in (o.x,o.y,o.z)]
def r(o):return [round(x,5) for x in (o.pitch,o.yaw,o.roll)]
def ref(o):return o.get_path_name().split('.')[0] if o else None
def snap():
    result={}
    for a in u.GameplayStatics.get_all_actors_of_class(editor.get_editor_world(),u.Actor):
        row=dict(label=a.get_actor_label(),pose=[v(a.get_actor_location()),r(a.get_actor_rotation()),v(a.get_actor_scale3d())],
            hidden=a.get_editor_property('hidden'),cls=a.get_class().get_name(),tags=list(map(str,a.tags)),components={})
        for comp in a.get_components_by_class(u.PrimitiveComponent):
            m=comp.static_mesh if isinstance(comp,u.StaticMeshComponent) else comp.get_skeletal_mesh_asset() if isinstance(comp,u.SkeletalMeshComponent) else None
            info=dict(mesh=ref(m),visible=comp.is_visible(),coll=str(comp.get_collision_enabled()),profile=str(comp.get_collision_profile_name()),
                world=[v(comp.get_world_location()),r(comp.get_world_rotation()),v(comp.get_world_scale())])
            if m:
                info['mats']=[ref(x) for x in comp.get_materials()]
                if isinstance(m,u.StaticMesh):
                    box=m.get_bounding_box()
                    info['box']=[v(box.min),v(box.max)]
                    info['tris']=m.get_num_triangles(0)
            row['components'][comp.get_name()]=info
        result[a.get_name()]=row
    return result
def inspect():
    for name,rel in scenes.items():
        loc=work/(name+'.json')
        if loc.exists():continue
        p=root/'Content/Maps'/(rel+'.umap')
        code=sha(p)
        assert levels.load_level('/Game/Maps/'+rel)
        data=snap()
        assert code==sha(p)
        loc.write_text(json.dumps(dict(file=rel,hash=code,actors=data),ensure_ascii=False),encoding='utf8')
        u.log(f'ART14 survey {name} {len(data)}')
if Path(__file__).stem=='Survey':inspect()
