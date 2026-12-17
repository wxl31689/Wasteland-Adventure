"""Generate an offline inventory for the current checkout. Reads names and sizes only."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import json
import os

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Saved' / 'Verification' / 'ProjectFolders.html'
HINT = {
    '.':'工程根目录，含 .uproject、开发约定、Git 与 VS 配置',
    'Source':'游戏模块、目标与构建规则', 'WastelandAdventure':'角色、控制器、基础模式与模块入口',
    'Components':'生命、体力、命中反馈与近战等组件', 'Gameplay':'训练场、训练目标或模板局内逻辑',
    'RainNight':'雨夜与到院章节的剧情、视角、字幕和音效代码', 'Tests':'自动化验证与测试工具',
    'Config':'输入、引擎、编辑器和游戏项目默认值，分享前检查本机配置',
    'Content':'UE 资产根，编辑器中对应 /Game','BenRenZaiChang':'《本人在場》自制场景与资源',
    'Maps':'按场景分组的关卡','Asylum':'榕埔療養院的正式到院关卡和灰盒基线',
    'Arrival':'到院章节的材质和组合模型','Gate':'正式入口的牌匾、庭院与湿石板资源',
    'Opening':'第一章报案和对话声音、灯管材质与场景陈设',
    'GateStudy':'雨夜和榕埔雨景早期地图，部分共享素材仍用于正式关卡',
    'Campus':'院区建筑、室内、通道和地面组合网格','Interior':'病房、室内标识和共用材质',
    'Night':'周家、街道、山地及雨夜记忆场景模型',
    'Input':'输入映射与操作资源','Actions':'单项输入动作','Touch':'触摸控制界面',
    'ThirdPerson':'第三人称基础角色、蓝图和示例地图','Characters':'角色与动作素材',
    'Mannequins':'Manny 和 Quinn 模板人偶','Rigs':'骨骼控制和重定向',
    'Meshes':'网格模型','Materials':'材质与材质实例','Textures':'纹理图像和表面数据',
    'Anims':'角色动画','Animations':'动画与蒙太奇','Animation':'动画通知与动画逻辑',
    'Combat':'近战动作资源','Unarmed':'徒手动作','Jump':'跳跃动作','Walk':'行走动作','Jog':'慢跑动作',
    'Death':'倒地动作','HitReact':'受击反应','Attack':'攻击动作','Aim':'瞄准姿态','AIM':'瞄准姿态',
    'Rifle':'模板长枪姿态动作','Pistol':'模板手枪姿态动作','Shared':'公用资源',
    'Manny':'Manny 人偶专用素材','Quinn':'Quinn 人偶专用素材',
    'LevelPrototyping':'模板原型场景通用套件','Interactable':'交互示例','Interactables':'模板可交互物',
    'JumpPad':'弹跳平台示例','Target':'训练靶示例','Door':'门示例','Assets':'配套资源',
    'Blueprints':'蓝图类','AI':'模板 AI 示例','UI':'界面','VFX':'视觉特效','Items':'道具示例',
    'Interfaces':'代码接口','Collections':'内容浏览器收藏分组','Developers':'个人工作区',
    '_GENERATED':'编辑器生成的资产，可能受地图引用','Wuxiaolong':'开发者名下的素材或分组',
    'Docs':'架构、规范、验收报告、资源清单和操作指南',
    'Binaries':'本机构建输出，关闭 UE 后可重建','DerivedDataCache':'派生数据缓存，再生成需要时间',
    'Intermediate':'本机中间产物，下次生成工程和编译时按需重建',
    'Saved':'本机运行数据，有备份和证据，不整目录清空'
}
LOCAL = {
    'Build':'模块编译、反射生成代码及链接中间件','CachedAssetRegistry':'缓存的资源索引',
    'PipInstall':'编辑器 Python 包环境','ReimportCache':'重新导入时的中间缓存',
    'Sandboxes':'独立烘焙工作区','ShaderAutogen':'自动生成的着色器头文件',
    'Verification':'构建和验收记录，含日志、截图及走图数据',
    'Autosaves':'自动保存备份，可用于恢复','Automation':'自动化输出','BouncedWavFiles':'PIE 混音录音',
    'Collections':'本机收藏分组','Config':'本机编辑器偏好与运行配置',
    'Crashes':'崩溃日志与转储，外发前检查隐私','Logs':'运行和编辑器日志',
    'ShaderDebugInfo':'材质着色器编译诊断','SourceControl':'版本控制本机状态',
    'ToolsetDevManifests':'工具清单','UnrealBuildTool':'UBT 辅助记录','SaveGames':'本地玩家存档'
}
def purpose(name):
    parts=name.split('/')
    if name.startswith('Content/__External'):
        return ('外置 Actor' if 'Actors' in parts[1] else '外置对象')+'，按关卡和哈希分桶，只能随对应地图在 UE 内管理'
    if name.startswith('Saved/Verification/Runtime311'):
        return '便携 Python 3.11.8，仅用于本机补足 UE 启动依赖'
    if name.startswith('Saved/Verification/Arrival'):
        return '到院章节构建与运行日志、分次截图和走图结果'
    if parts[0] in ('Saved','Binaries','DerivedDataCache','Intermediate'):
        if len(parts)>1 and parts[0] in ('Saved','Intermediate'):
            return LOCAL.get(parts[1],HINT[parts[0]])
        return HINT[parts[0]]
    if parts[0]=='Tests' and len(parts)>1:
        return {'Asylum':'到院制作、声音导入与 PIE 走图','GateStudy':'雨景原型和室内素材工具',
                'RainNight':'雨夜生成、观察和路线验证'}.get(parts[1],'本机测试输出')
    for variant,label in [('Variant_Combat','战斗'),('Variant_SideScrolling','横版'),('Variant_Platforming','平台跳跃')]:
        if variant in parts:
            return label+'模板 · '+HINT.get(parts[-1],'官方变体，保留供参考')
    return next((HINT[x] for x in reversed(parts) if x in HINT),'工程辅助目录')

def scan():
    folders={}
    errors=[]
    for path,dirs,files in os.walk(ROOT,topdown=False,onerror=lambda e: errors.append(str(e))):
        name=Path(path).relative_to(ROOT).as_posix()
        count=total=0
        types=Counter()
        for f in files:
            try:
                total+=os.stat(os.path.join(path,f),follow_symlinks=False).st_size
            except OSError as e:
                errors.append(str(e))
                continue
            count+=1
            types[Path(f).suffix or '(无扩展名)']+=1
        own=count
        for d in dirs:
            child=folders.get((Path(name)/d).as_posix())
            if child:
                count+=child[3]
                total+=child[4]
        examples='、'.join(sorted(files)[:3])
        folders[name]=[name,purpose(name),own,count,total,examples,' '.join(k+' ×'+str(v) for k,v in types.most_common(4))]
    if errors:
        raise RuntimeError(errors[:3])
    return [folders[k] for k in sorted(folders)]

PAGE=r"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<title>榕埔 · 工程目录</title>
<style>body{font:15px/1.65 system-ui;margin:3vw;color:#d6e2dc;background:#0c1919}
h1{font-weight:500}input,select,button{font:inherit;padding:8px;background:#1c3433;color:white;border:1px solid #506e64;border-radius:5px}
input{width:42%}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:12px;border-bottom:1px solid #28413e;text-align:left}
th{color:#eac28e}td:first-child{color:#96d9c0;font-family:monospace;width:32%}td{overflow-wrap:anywhere}
label{margin:0 12px}nav{background:#0c1919;position:sticky;top:0;padding:8px 0}small{color:#92afa8}</style>
<small>本人在場　 /　 UE 5.9　 /　 @TIME@</small><h1>工程目录</h1>
<p>统计包含空目录与自动生成的子目录。文件示例和类型只统计本层，大小包含下级。搜索会检查完整路径、用途及示例。</p>
<nav><select id="group"><option value="">全部根目录</option></select> <input id="query" type="search" placeholder="搜索院门、Arrival、测试或文件夹路径">
<label><input type="checkbox" style="width:auto" id="compact" checked>只看常用目录</label>
<button id="prev">上一页</button> <span id="total"></span> <button id="next">下一页</button></nav>
<table><thead><tr><th>路径</th><th>用途</th><th>本层 / 递归</th><th>大小</th><th>本层示例与类型</th></tr></thead><tbody id="rows"></tbody></table>
<script>
const all=@DATA@, el=id=>document.getElementById(id), limit=80
let page=0
for(const [name] of all)if(!name.includes('/')&&name!=='.')el('group').add(new Option(name,name))
function render(){
 const g=el('group').value, q=el('query').value.trim().toLowerCase()
 const list=all.filter(r=>(!g||r[0].split('/')[0]===g)&&(!q||r.join(' ').toLowerCase().includes(q))&&
 (q||!el('compact').checked||!/^((DerivedDataCache|Binaries|Saved|Intermediate)\/[^/]+\/|Content\/__External[^/]+\/)/.test(r[0])))
 el('total').textContent=list.length+' 项 · '+(page+1)+' / '+Math.max(1,Math.ceil(list.length/limit))
 el('prev').disabled=!page
 el('next').disabled=(page+1)*limit>=list.length
 el('rows').replaceChildren()
 for(const [name,desc,own,count,bytes,files,types] of list.slice(page*limit,(page+1)*limit)){
 const row=el('rows').insertRow()
 for(const field of [name,desc,own+' / '+count,bytes<1048576?Math.ceil(bytes/1024)+' KiB':(bytes/1048576).toFixed(1)+' MiB',files+' '+types])row.insertCell().textContent=field
 }}
for(const id of ['query','group','compact'])el(id).oninput=()=>{page=0;render()}
for(const id of ['prev','next'])el(id).onclick=()=>{page+=id==='prev'?-1:1;render();scrollTo(0,0)}
render()
</script></html>"""

if __name__=='__main__':
    OUT.parent.mkdir(exist_ok=True,parents=True)
    rows=scan()
    data=json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c')
    OUT.write_text(PAGE.replace('@TIME@',datetime.now().strftime('%Y-%m-%d %H:%M')).replace('@DATA@',data),encoding='utf-8')
    print(len(rows)-1,'folders',rows[0][3],'files')
    for r in rows:
        if '/' not in r[0]:
            print(r[0],r[3],round(r[4]/1048576,1),'MiB')