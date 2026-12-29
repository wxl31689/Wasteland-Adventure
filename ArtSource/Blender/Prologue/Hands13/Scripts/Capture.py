from pathlib import Path
import csv
import hashlib
import io
import json
import sys
import xml.etree.ElementTree as ET
import zipfile

import numpy as np

# Offline only. Source links, licence credits and retargeting limits are in FP13_Home.md.
# Raw optically tracked markers are in centimetres after conversion.
INPUTS = {
    'Task1_Reaching_User0.csv': '30a0ee03c97ec37b8e79a0bb24862d27d8396a1caf43e94a8a7e405ff31da802',
    'Task1_Grasped_User0.csv': '683ce96b76b0e925a37b2b0059ac602fd848f042e9d40e8bcc5e1790011e2093',
    'hand.zip': '64abcd5dc7f13015cfe28a88fc0e7dcf433112e8e8b2e4897bf8cf483c4ff287',
    'HJK3.zip': 'f5c3f57fe5e7ff0dd0191d79d14ac82edf5b04ab06941ef76cb61dff8bd5b323',
}


def norm(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    n = norm(x)
    assert n.min() > 1e-6
    return x / n[..., None]


def rig(p, forward, across):
    x = unit(forward)
    z = unit(np.cross(x, across))
    axes = np.stack([x, np.cross(z, x), z], axis=2)
    return p[:, 0], axes, np.einsum('tij,tjk->tik', p[:, -10:] - p[:, :1], axes)


def reach(folder, obj):
    rows = []
    for ph in ('Reaching', 'Grasped'):
        with (folder / f'Task1_{ph}_User0.csv').open(encoding='utf-8-sig') as src:
            data = [r[7:44] for r in csv.reader(src) if r[1:5] == [obj, 'right', 'move', '0']]
        rows.extend(data)
        if ph == 'Reaching':
            contact = len(rows)
    a = np.asarray(rows, dtype=float)
    t = a[:, 0] * .001
    assert np.all(np.diff(t) > 0) and np.isfinite(a).all()
    p = a[:, 1:].reshape(-1, 12, 3)
    # S1 wrist, S2 metacarpal, S3..7 proximal, S8..12 fingertips.
    return t, rig(p, p[:, 1] - p[:, 0], p[:, 6] - p[:, 3]), contact


def capture(z, name, start, stop):
    lines = z.read(name + '.tsv').decode().splitlines()
    assert 'FREQUENCY\t100' in lines
    head = next(i for i, line in enumerate(lines) if line.startswith('Frame'))
    fields = lines[head].strip().split('\t')
    keys = ['hand_top', 'hand_left', 'hand_right'] + [
        f + '_' + m for m in ('middle', 'tip') for f in ('thumb', 'index', 'middle', 'ring', 'little')]
    ix = [fields.index(k + ' ' + d) for k in keys for d in 'XYZ']
    rows = [row.split('\t') for row in lines[head + 1 + start:head + 1 + stop]]
    t = np.array([float(r[1]) for r in rows])
    p = np.array([[float(row[j]) for j in ix] for row in rows]).reshape(-1, 13, 3) * .1
    assert len(p) == stop - start and np.isfinite(p).all() and np.allclose(np.diff(t), .01)
    return t, rig(p, p[:, 0] - .5 * (p[:, 1] + p[:, 2]), p[:, 2] - p[:, 1])


def hold(src, trial):
    # RGB-HJK V3. Five blocks of five repetitions, active holds only.
    with zipfile.ZipFile(src) as outer:
        xlsx = outer.read('RGB-HJK dataset/Processed/Subject01.xlsx')
    with zipfile.ZipFile(io.BytesIO(xlsx)) as book:
        rows = ET.fromstring(book.read('xl/worksheets/sheet1.xml')).findall('.//{*}row')[1:]
        a = np.array([[float(x.findtext('{*}v')) for x in row] for row in rows])
    q = a[(a[:, 1] == trial) & (a[:, 2] == 5 * (trial - 1) + 1)]
    assert len(q) > 40 and np.all(np.diff(q[:, 0]) > 0) and np.isfinite(q).all()
    j = q[:, 3:]  # Thumb CMC/MCP/IP and MCP/PIP for the four fingers
    return q[:, 0], np.column_stack([j[:, :3].mean(1), j[:, 3:].reshape(-1, 4, 2).mean(2)])


def smooth(x):
    return x * x * (3 - 2 * x)


def sample(t, values, n):
    grid = np.linspace(t[0], t[-1], n)
    flat = values.reshape(len(t), -1)
    return np.stack([np.interp(grid, t, a) for a in flat.T], 1).reshape((n,) + values.shape[1:])


def lowpass(a):
    p = np.pad(a, [(2, 2)] + [(0, 0)] * (a.ndim - 1), mode='edge')
    return sum(w * p[j:j+len(a)] for j, w in enumerate([1, 4, 6, 4, 1])) / 16


def travel(d):
    s = np.cumsum(np.abs(np.diff(d, axis=0, prepend=d[:1])), axis=0)
    return s / np.maximum(s[-1], .00001)


def cumulative(p):
    s = np.cumsum(norm(np.diff(p, axis=0, prepend=p[:1])), axis=0)
    return s / np.maximum(s[-1], .00001)


def phase(seq, a, b, active=None):
    t, (w, axes, fingers) = seq[:2]
    t = t[a:b]
    assert len(t) >= 15
    n = 49
    u = np.linspace(0, 1, n)
    path = lowpass(sample(t, w[a:b], n))
    basis = lowpass(sample(t, axes[a:b], n))
    digits = lowpass(sample(t, fingers[a:b], n))
    # Finger paths are evaluated in the palm frame so a wrist turn cannot close a finger.
    segments = unit(digits[:, 5:] - digits[:, :5])
    bends = .68 * cumulative(digits[:, 5:]) + .32 * cumulative(segments)
    # Relative log rotation. Remove the end-to-end swing already supplied by the prop.
    rel = basis[0].T @ basis
    rot = .5 * np.stack([rel[:, 2, 1] - rel[:, 1, 2], rel[:, 0, 2] - rel[:, 2, 0],
                          rel[:, 1, 0] - rel[:, 0, 1]], axis=1)
    turns = np.arctan2(norm(rot), (np.trace(rel, axis1=1, axis2=2) - 1) * .5)
    rot *= (np.degrees(turns) / norm(rot).clip(.00001))[:, None]
    residual = rot - rot[:1] - (rot[-1:] - rot[:1]) * u[:, None]
    residual *= np.sin(np.pi * u[:, None]) ** 2
    residual = 6 * np.tanh(residual / 8)
    if active is not None:
        times, joint = active
        bends = .55 * bends + .45 * travel(lowpass(sample(times, joint, n)))
    # The grip paths are constrained to start/end at the measured game anchors.
    digit = .72 * bends + .28 * u[:, None]
    timing = .7 * cumulative(path) + .3 * smooth(u)
    data = np.column_stack([timing, residual, digit])
    assert np.max(abs(data[-1, 4:] - 1)) < .0001 and np.all(np.isfinite(data))
    return dict(frames=len(t), duration=round(float(t[-1] - t[0]), 5),
                samples=data[::2].round(5).tolist())


def build(ref):
    for name, digest in INPUTS.items():
        assert hashlib.sha256((ref / name).read_bytes()).hexdigest() == digest, name
    cup, cylinder = reach(ref, 'cup'), reach(ref, 'bottle')
    with zipfile.ZipFile(ref / 'hand.zip') as z:
        page = capture(z, 'passport_set0', 792, 1218)
        lift = capture(z, 'inescop_pair_of_protector_grasp_point_c_spherical_set1', 156, 773)
        knob = capture(z, 'electronic_set0', 177, 974)
    phone, paper = (hold(ref / 'HJK3.zip', i) for i in (3, 4))
    # Named analogues, not matching performances. Ranges are relative to each crop.
    return dict(inputs=INPUTS, holdSamples=[len(paper[0]), len(phone[0])], tracks={
        'Cup': [phase(cup, 0, cup[2]), phase(cup, cup[2], None),
                phase(knob, 213, 669), phase(knob, 669, None)],
        'Slip': [phase(page, 0, 143), phase(page, 143, 246),
                 phase(page, 246, 353, paper), phase(page, 353, None)],
        'Phone': [phase(cylinder, 0, cylinder[2]), phase(cylinder, cylinder[2], None),
                  phase(lift, 187, 421, phone), phase(lift, 421, None)],
        'Door': [phase(knob, 0, 107), phase(knob, 107, 213),
                 phase(knob, 213, 669), phase(knob, 669, None)]
    })


def header(data):
    rows = ['// Generated by Hands13/Scripts/Capture.py. See FP13_Home.md for attribution.',
            '// Path, local roll/pitch/yaw residual (degrees), five independent finger phases.',
            'static constexpr FSample Samples[4][4][25] = {']
    for action, stages in data['tracks'].items():
        rows.append('    { // ' + action)
        for st in stages:
            rows.append('        {')
            for values in st['samples']:
                rows.append('            {' + ', '.join(f'{v:.5f}f' for v in values) + '},')
            rows.append('        },')
        rows.append('    },')
    return '\n'.join(rows + ['};', ''])


if __name__ == '__main__':
    folder, dest = map(Path, sys.argv[1:])
    output = build(folder)
    dest.mkdir(parents=True, exist_ok=False)
    (dest/'Tracks.json').write_text(json.dumps(output, separators=(',', ':')) + '\n', encoding='utf8', newline='\n')
    (dest/'WAHomeSamples.inl').write_text(header(output), encoding='utf8', newline='\n')
    for action, phases in output['tracks'].items():
        print(action, [(r['frames'], r['duration']) for r in phases])
