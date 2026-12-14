"""Add the native montage hit event using Unreal's asset API, preserving the existing montage."""
import json
import hashlib
from pathlib import Path
import unreal
root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
evidence = root / 'Saved/Verification/Phase3_4_2'
baseline = json.loads((evidence / 'Baseline/FileHashes.json').read_text(encoding='utf-8-sig'))
relative = 'Content/ThirdPerson/Animations/Combat/AM_Player_BasicAttack.uasset'
expected = next(x['SHA256'] for x in baseline if x['Path'].replace('\\', '/') == relative)
if hashlib.sha256((root / relative).read_bytes()).hexdigest().upper() != expected:
    raise RuntimeError('Montage changed since 3.4.2 baseline; refusing to overwrite')
montage = unreal.load_asset('/Game/ThirdPerson/Animations/Combat/AM_Player_BasicAttack')
events = unreal.AnimationLibrary.get_animation_notify_events(montage)
if events:
    raise RuntimeError('Existing notifies require review before adding the hit event')
unreal.AnimationLibrary.add_animation_notify_track(montage, 'AttackTiming')
notify = unreal.AnimationLibrary.add_animation_notify_event(montage, 'AttackTiming', 0.30, unreal.AnimNotify_PlayMontageNotify)
notify.set_editor_property('notify_name', 'AttackHitCheck')
if not unreal.EditorAssetLibrary.save_loaded_asset(montage, only_if_is_dirty=False):
    raise RuntimeError('Failed to save real montage notify')
events = unreal.AnimationLibrary.get_animation_notify_events(montage)
if len(events) != 1:
    raise RuntimeError('Expected exactly one hit event')
(evidence / 'NotifyConfiguration.json').write_text(json.dumps({'asset': montage.get_path_name(), 'event': 'AttackHitCheck', 'source_time': 0.30, 'play_rate': 2.0, 'expected_world_delay': 0.15, 'native_branching_point': True, 'count': len(events)}, indent=2), encoding='utf-8')
unreal.log('ATTACK_HIT_NOTIFY_CONFIGURED source_time=0.30 world_delay=0.15')
