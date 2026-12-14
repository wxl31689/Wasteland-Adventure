"""Create real in-place feedback/death montages using Unreal asset factories, never binary stubs."""
import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
evidence=root/'Saved/Verification/Phase3Complete'
folder='/Game/ThirdPerson/Animations/Combat'
records=[]
for source,name,loop_hold in [
 ('/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Lgt_01','Player_HitReact',False),
 ('/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01','Player_Death',True)]:
 seq_path=folder+'/AS_'+name+'_InPlace'
 montage_path=folder+'/AM_'+name
 for path in (seq_path,montage_path):
  if unreal.EditorAssetLibrary.does_asset_exist(path):raise RuntimeError('Refusing to overwrite '+path)
 original=unreal.load_asset(source)
 seq=unreal.EditorAssetLibrary.duplicate_asset(source,seq_path)
 if not seq:raise RuntimeError('Sequence duplication failed')
 seq.set_editor_property('enable_root_motion',False)
 seq.set_editor_property('force_root_lock',True)
 factory=unreal.AnimMontageFactory();factory.set_editor_property('source_animation',seq)
 montage=unreal.AssetToolsHelpers.get_asset_tools().create_asset('AM_'+name,folder,unreal.AnimMontage,factory)
 if not montage:raise RuntimeError('Native montage factory failed')
 for prop in ('blend_in','blend_out'):
  blend=montage.get_editor_property(prop);blend.set_editor_property('blend_time',0.06);montage.set_editor_property(prop,blend)
 if loop_hold:montage.set_editor_property('enable_auto_blend_out',False)
 for asset in (seq,montage):
  if not unreal.EditorAssetLibrary.save_loaded_asset(asset,only_if_is_dirty=False):raise RuntimeError('Save failed '+asset.get_path_name())
 records.append({'source':source,'sequence':seq_path,'montage':montage_path,'source_seconds':seq.get_play_length(),'root_motion':False,'hold_final_pose':loop_hold,'slot':str(montage.get_editor_property('slot_anim_tracks'))})
bp=unreal.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter');bp.modify()
default=unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(bp))
hit=default.get_hit_feedback_component();life=default.get_life_component()
hit.modify();life.modify()
hit.set_editor_property('hit_montage',unreal.load_asset(folder+'/AM_Player_HitReact'))
life.set_editor_property('death_montage',unreal.load_asset(folder+'/AM_Player_Death'))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
if not unreal.EditorAssetLibrary.save_loaded_asset(bp,only_if_is_dirty=False):raise RuntimeError('Player BP save failed')
attack=default.get_combat_component().get_attack_montage()
for rec in records:
 montage=unreal.load_asset(rec['montage'])
 if montage.get_editor_property('skeleton')!=attack.get_editor_property('skeleton'):raise RuntimeError('Incompatible skeleton '+rec['montage'])
evidence.mkdir(parents=True,exist_ok=True)
(evidence/'LifeFeedbackAssets.json').write_text(json.dumps({'assets':records,'feedback_seconds':0.2,'respawn_seconds':3.0,'attack_reference_preserved':attack.get_path_name()},indent=2),encoding='utf-8')
unreal.log('PHASE3_LIFE_FEEDBACK_ASSETS_SAVED')
