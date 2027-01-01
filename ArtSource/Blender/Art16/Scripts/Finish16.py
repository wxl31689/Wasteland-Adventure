"""Build reversible material variants. Original master graphs, masks and text remain intact."""
from Intake import *
def make():
    mapping={}
    for pkg,row in read(out/'Census.json')['materials'].items():
        leaf=pkg.split('/')[-1]
        if not leaf.startswith('M_CH15_') or row['parent']!=pkg:continue
        assert sha(file(pkg))==row['hash']
        name=leaf.replace('CH15','CH16')
        dest=surface+'/'+name
        mapping[pkg]=dest
        if current(dest,row['hash']):continue
        m=tools.duplicate_asset(name,surface,load(pkg))
        prop=mp.MP_BASE_COLOR
        old=me.get_material_property_input_node(m,prop)
        channel=me.get_material_property_input_node_output_name(m,prop) or ''
        assert old
        wp=me.create_material_expression(m,u.MaterialExpressionWorldPosition,-810,3010)
        material=leaf.removeprefix('M_CH15_')
        # Small-town oak, wallpaper and institutional enamel occupy distinct value ranges.
        code="""
float3 q=(float3)P;
float3 n=abs(normalize(cross(ddx(q),ddy(q))));
float2 coord = n.z>max(n.x,n.y) ? q.xy : float2(n.x>n.y?q.y:q.x, q.z);
float3 a=Prior.rgb;
float wash=sin(coord.x*.132 + 1.7*sin(coord.y*.029))*sin(.063*coord.x-.081*coord.y);
float pore=sin(coord.y*.87+sin(coord.x*.23))*sin(coord.x*.8+coord.y*.53);
float stain=sin(.051*coord.x+cos(coord.y*.044))*cos(.116*coord.y+.8*sin(coord.x*.035));
float3 result=a;
"""
        if material=='PR03_Plaster':
            code+="""
float h=q.z+6000;
float home=q.y<1100 ? 1 : 0;
float paper=smoothstep(104,119,h)*(1-smoothstep(295,300,h))*(1-smoothstep(.1,.7,n.z));
float s=coord.x+.57*sin(.28*h);
float pin=smoothstep(.947,.998,cos(.909*s));
float petal=pow(abs(cos(s*.241)*sin(h*.24+sin(s*.24))),9);
float lum=dot(a,float3(.28,.61,.11));
float3 flax=lerp(float3(.30,.38,.35),float3(.6,.48,.31),home)*(.53+.48*lum+.025*wash+.019*stain-.067*pin-.091*petal*home);
float age=1-.13*saturate(1-(h-108)*.03)*(.7+.3*stain);
result=lerp(a*float3(.8,.76,.71),flax*age,paper*smoothstep(.16,.32,lum));
"""
        elif material.startswith('PR03'):
            code+="""
float isDay=q.y<1100?1:0;
float wood=saturate((a.r-a.b)*4.)*smoothstep(.025,.16,a.r);
float3 dye=lerp(float3(.73,.81,.84),float3(.91,.855,.76),isDay);
float3 finish=lerp(dye,float3(.73,.59,.51),wood);
result=a*finish*(.961+.033*stain+.025*wash+.012*pore);
"""
        else:
            code+="""
float leak=sin(.057*coord.x+.34*sin(.022*coord.y))*sin(.32*coord.x+.21*sin(.041*coord.y));
float damp=(1-n.z)*(.5+.5*leak)*saturate(1-abs(fmod(q.z+3600,360)-24)/92.);
float grain=saturate(.72+.11*stain+.069*wash+.042*pore-.19*damp);
result=a*lerp(float3(.63,.71,.65),float3(1.13,1.12,1.06),grain);
"""
        code+="return max(result,float3(0,0,0));"
        node=setp(me.create_material_expression(m,u.MaterialExpressionCustom,-440,3080),description='1984 finish',
                  output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,code=code,
                  inputs=[setp(u.CustomInput(),input_name=u.Name(pin)) for pin in ['Prior','P']])
        assert me.connect_material_expressions(old,channel,node,'Prior')
        assert me.connect_material_expressions(wp,'',node,'P')
        assert me.connect_material_property(node,'',prop)
        me.recompile_material(m)
        record(m,row['hash'],dict(kind='finish',prior=pkg))
    cmd('Editor.AsyncAssetCompilationFinishAll')
    u.log('ART16 FINISH_OK '+str(len(mapping)))
    return mapping
