"""Derive an aggregate reach and squeeze curve from the MIT Grasp-Dataset.
Input directory contains the Task1 feature CSVs for the first five available IDs.
No UE or Blender installation is required for this offline step.
"""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


def sample(rows):
    # These recordings have nonuniform timestamps. Integrate wrist speed to arc length.
    obs = np.asarray(rows, dtype=float)
    elapsed = obs[:, 0] - obs[0, 0]
    assert np.isfinite(obs).all() and (np.diff(elapsed) > 0).all()
    t = elapsed / elapsed[-1]
    speed = np.maximum(obs[:, 1], 0)
    length = np.r_[0, np.cumsum(np.diff(t) * (speed[1:] + speed[:-1]) / 2)]
    assert length[-1] > 0
    grid = np.linspace(0, 1, 101)
    curves = np.array([np.interp(grid, t, col) for col in [length / length[-1], *obs[:, 2:].T]])
    return curves, elapsed[-1], t[speed.argmax()]


def fit(folder):
    users = [0, 1, 4, 5, 6]
    trials = defaultdict(lambda: defaultdict(list))
    hashes = {}
    for phase in ['Reaching', 'Grasped']:
        for uid in users:
            file = folder / f'Task1_{phase}_User{uid}.csv'
            hashes[file.name] = hashlib.sha256(file.read_bytes()).hexdigest()
            with file.open(encoding='utf-8-sig', newline='') as fp:
                for row in csv.DictReader(fp):
                    if row['object'] != 'cup' or row['action'] != 'move':
                        continue
                    assert row['phase'] == phase and int(row['userID']) == uid
                    key = (uid, row['side'], row['trialID'])
                    trials[key][phase].append([float(row[k]) for k in
                        ['frameTimeStamp', 'vw', 'tia', 'tma', 'tra', 'tla']])
    assert len(trials) == 20
    reach, load, times = [], [], []
    for trial in trials.values():
        before, a, peak = sample(trial['Reaching'])
        after, b, _ = sample(trial['Grasped'])
        reach.append(before)
        load.append(after)
        times.append([a, b, peak])
    travel = np.median(reach, axis=0)
    squeeze = np.median(load, axis=0)
    # Map each median thumb-finger span onto its own open/closed pair.
    span = squeeze[1:, :1] - squeeze[1:, -1:]
    assert np.min(span) > 0
    curl = (squeeze[1:, :1] - squeeze[1:]) / span
    curl = np.maximum.accumulate(curl.clip(0, 1), axis=1)
    return dict(source='https://github.com/Reyhaneh-Sabbagh/Grasp-Dataset',
                revision='83fa3bdcdda37b5f80978fc7f8c17a1de04dfc7b',
                credit='Copyright (c) 2025 Reyhaneh-Sabbagh (MIT)', inputs=hashes,
                selection='Task 1, cup, move, both target sides', trials=len(trials),
                **dict(zip(['reachMs', 'loadMs', 'peakPhase'], np.median(times, axis=0).round(5).tolist())),
                reach=travel[0, ::10].round(5).tolist(), settle=squeeze[0, ::10].round(5).tolist(),
                thumbIndexCm=travel[1, ::10].round(3).tolist(),
                closure25_50_75=curl[:, 25:76:25].T.round(4).tolist())


if __name__ == '__main__':
    source, dest = map(Path, sys.argv[1:])
    profile = fit(source)
    with dest.open('x', encoding='utf8', newline='\n') as fp:
        json.dump(profile, fp, indent=2, allow_nan=False)
        fp.write('\n')
    print({k: v for k, v in profile.items() if k != 'inputs'})
