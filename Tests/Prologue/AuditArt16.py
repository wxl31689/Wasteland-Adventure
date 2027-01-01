"""Check the delivered Art16 assets, placement receipts, motion replay and original screenshots offline."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import math

root = Path(__file__).resolve().parents[2]
art = root / 'ArtSource/Blender/Art16'
docs = root / 'Docs/Development/ART16'
mount = '/Game/BenRenZaiChang/CedarHollow/Art16/'


def read(p):
    return json.loads(p.read_bytes())


def check(p, digest):
    with p.open('rb') as stream:
        actual = hashlib.file_digest(stream, 'sha256').hexdigest()
    if actual != digest:
        if p.suffix in {'.py', '.cpp', '.h', '.inl', '.md', '.html', '.json'}:
            raw = p.read_bytes()
            lf = raw.replace(b'\r\n', b'\n')
            variants = [lf, lf.replace(b'\n', b'\r\n')]
            if raw in variants and any(hashlib.sha256(x).hexdigest() == digest for x in variants):
                return
        raise ValueError(f'Content changed at {p}')


def verify():
    if not __debug__:
        raise RuntimeError('Run with Python assertions enabled')
    release = read(docs / 'Release.json')
    old = read(root / 'Tests/Prologue/Art15Maps.json')
    maps = read(root / 'Tests/Prologue/Art16Maps.json')
    inputs = read(art / 'Plan.json')
    imported = release['packages']
    for path, digest in release['files'].items():
        check(root / path, digest)
    for name, row in imported.items():
        assert name.startswith(mount)
        check(root / 'Content' / (name[6:] + '.uasset'), row['hash'])
    models = {}
    for batch in ['Arms', 'Town', 'Campus', 'Layers', 'Wards']:
        for key, row in read(art / batch / 'Models.json').items():
            assert key not in models and inputs[key]['original'] == row['source']
            models[key] = row
            pkg = imported[mount + key]
            assert pkg['source'] == row['sha'] and row['tris'] > 0 and row['uv'] >= 1
            check(art / batch / (key + '.fbx'), row['sha'])
            if batch == 'Arms':
                assert sorted(row['poses']) == pkg['poses']
                assert imported[mount + key + '_Skeleton']['kind'] == 'skeleton'
            else:
                assert pkg['tris'] == row['tris']
                assert max(math.dist(a, b) for a, b in zip(pkg['box'], row['box'])) < .055
                assert set(pkg['order']) <= set(row['slots'])
    assert models.keys() == inputs.keys() and len(models) == 407
    assert len(imported[mount + 'SK_FP13_Home']['poses']) == 47
    assert Counter(r['kind'] for r in imported.values()) == dict(
        static=404, hand=3, skeleton=3, texture=2, material=16, finish=17)
    visible = Counter()
    for room, count in [('Home', 62), ('Station', 81), ('Campus', 451)]:
        row = maps[room]
        assert row['verified'] and row['before'] == old[room]['after']
        assert release['game']['levels'][room]['sha256'].lower() == row['after']
        assert release['game']['levels'][room]['screenPercentage'] == 100
        assert release['game']['levels'][room]['surfaces'] == len(row['changes']) == count
        check(root / release['maps'][room], row['after'])
        for spec in row['changes'].values():
            assert spec['render'].startswith(mount) and spec['render'] in imported
            assert spec['source'] == models[spec['render'].split('/')[-1]]['source']
            assert all(m and (not m.startswith(mount) or m in imported) for m in spec['mats'])
            visible[spec['render'].split('/')[-1]] += 1
        assert sum(bool(d['proxy']) for d in row['changes'].values()) == (7 if room == 'Campus' else 0)
    assert len(visible) == 398 and sum(visible.values()) == 594
    for key, row in release['frames'].items():
        assert row['hash'] == imported[mount + key]['hash'] and not row['after']['bad']
    poses = read(art / 'PoseQA.json')
    assert len(poses) == 180 and all(not x[-1] and .96 < x[-2] < 1.04 for x in poses)
    movement = read(docs / 'Contact.json')
    assert movement['complete'] and not movement.get('historicalMotionOnly')
    assert movement['sha256']['Result.json'] == release['resultSHA256']
    check(art / 'Arms/SK_FP13_Home_Game.blend', movement['sha256']['SK_FP13_Home_Game.blend'])
    check(art / 'Town/Game.blend', movement['sha256']['Game.blend'])
    assert set(movement['actions']) == {'Cup', 'Phone', 'StationPhone', 'Slip', 'Door'}
    for key, trace in movement['actions'].items():
        assert trace['complete'] and trace['held_samples'] and not trace['hits']
        assert trace['frames'] == release['game']['samples'][key]
        assert trace['max_anchor_mm'] < .25 and trace['nail']['max_change'] < .04
        assert min(trace['lowest_mm']) >= -.03
        assert all(all(g is not None and 0 <= g < 2.5 for g in row[:2])
                   for row in trace['thumb_to_pinky_mm'].values())
        if key in {'Cup', 'Slip'}:
            table = trace['table']
            assert table['radius_cm'] == 85 and table['rest_tolerance_mm'] == .03
            if table['below_plane_frames']:
                assert table['unbounded_hand_min_mm'] < 0
                assert table['min_radial_gap_mm'] > 0 or table['unbounded_hand_min_mm'] >= -.03
    assert release['game']['complete'] and release['game']['stages'][-1] == 6
    for key, item in release['game']['pictures'].items():
        check(docs / 'PIE' / (key + '.png'), item['sha256'].lower())
    print('ART16_OK', len(models), 'models,', sum(visible.values()), 'placements,',
          len(imported), 'packages,', sum(release['game']['samples'].values()), 'frames')


if __name__ == '__main__':
    verify()
