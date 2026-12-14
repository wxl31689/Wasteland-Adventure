"""One-time real Unreal asset creation, guarded against overwriting an existing asset."""
import hashlib
import json
from pathlib import Path
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
evidence = root / 'Saved/Verification/Phase3_4_1'
baseline = json.loads((evidence / 'Baseline/FileHashes.json').read_text(encoding='utf-8-sig'))
hashes = {item['Path'].replace('\\', '/'): item['SHA256'] for item in baseline}
bp_path = '/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'
source_path = '/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_01'
for relative in ['Content/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.uasset',
                 'Content/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_01.uasset']:
    if hashlib.sha256((root / relative).read_bytes()).hexdigest().upper() != hashes[relative]:
        raise RuntimeError('Asset changed since baseline: ' + relative)
folder = '/Game/ThirdPerson/Animations/Combat'
sequence_path = folder + '/AS_Player_BasicAttack_InPlace'
montage_path = folder + '/AM_Player_BasicAttack'
for name in [sequence_path, montage_path]:
    if unreal.EditorAssetLibrary.does_asset_exist(name):
        raise RuntimeError('Refusing to overwrite existing asset: ' + name)
source = unreal.load_asset(source_path)
sequence = unreal.EditorAssetLibrary.duplicate_asset(source_path, sequence_path)
sequence.set_editor_property('enable_root_motion', False)
sequence.set_editor_property('force_root_lock', True)
sequence.set_editor_property('root_motion_root_lock', unreal.RootMotionRootLock.REF_POSE)
unreal.AnimationLibrary.remove_all_animation_notify_tracks(sequence)
factory = unreal.AnimMontageFactory()
factory.set_editor_property('target_skeleton', sequence.get_editor_property('skeleton'))
factory.set_editor_property('source_animation', sequence)
montage = unreal.AssetToolsHelpers.get_asset_tools().create_asset('AM_Player_BasicAttack', folder, unreal.AnimMontage, factory)
if not montage:
    raise RuntimeError('Unreal AnimMontageFactory did not create the montage')
for property_name in ['blend_in', 'blend_out']:
    blend = montage.get_editor_property(property_name)
    blend.set_editor_property('blend_time', 0.05 if property_name == 'blend_in' else 0.08)
    montage.set_editor_property(property_name, blend)
bp = unreal.load_asset(bp_path)
bp.modify()
default = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(bp))
combat = default.get_combat_component()
combat.modify()
combat.set_editor_property('attack_montage', montage)
combat.set_editor_property('attack_animation_play_rate', 2.0)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
for asset in [sequence, montage, bp]:
    if not unreal.EditorAssetLibrary.save_loaded_asset(asset, only_if_is_dirty=False):
        raise RuntimeError('Unreal failed to save: ' + asset.get_path_name())
default = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(bp))
if default.get_combat_component().get_attack_montage() != montage:
    raise RuntimeError('Player Blueprint did not retain the montage reference')
report = {'source': source_path, 'source_unchanged': True,
          'sequence': sequence.get_path_name(), 'montage': montage.get_path_name(),
          'length': montage.get_play_length(), 'rate': 2.0, 'expected_play_seconds': montage.get_play_length() / 2.0,
          'root_motion': False, 'force_root_lock': True,
          'slot_tracks': str(montage.get_editor_property('slot_anim_tracks')),
          'anim_blueprint_unchanged': '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed',
          'damage_timing': 'Unchanged immediate phase 3.3; no attack hit notify in task 3.4.1'}
(evidence / 'AssetConfiguration.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
unreal.log('COMBAT_MONTAGE_ASSETS_CONFIGURED ' + str(evidence / 'AssetConfiguration.json'))
