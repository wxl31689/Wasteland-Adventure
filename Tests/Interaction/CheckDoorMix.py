"""CheckDoorMix.py <PIE_*/Result.json> <matching UE log> <new .json>

Measure event timing against a realtime UE master-submix bounce. This does not
measure the listener's speaker latency. No microphone or OS audio access.
"""
from array import array
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import wave


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def review(result, log):
    run = json.loads(result.read_bytes())
    info = run["audio"]
    assert run["complete"] and "error" not in info
    recording = result.parents[4] / info["wav"]
    assert recording.name == "I02_" + result.parent.name + ".wav"
    assert sha(recording) == info["sha256"]
    raw = log.read_text(encoding="utf8", errors="replace")
    assert result.parent.name in raw and "I02 PLAY_OK" in raw
    start = info["start"]
    events = [(int(i), float(t), int(on)) for i, t, on in
              re.findall(r"I02 cue=(\d+) world=([\d.]+) playing=([01])", raw) if start <= float(t) <= info["stop"]]
    assert [(i, on) for i, t, on in events] == [(k, 1) for k in range(6)], events
    rows = [x for x in run["states"] if x["take"] == "normal"]
    # Compare notifications to actual sampled mechanical transitions.
    for (idx, t, _), threshold in zip(events[1:], (.715, 1.16, 1.16, 1.97, 2.8)):
        first = next(row for row in rows if row["time"] >= threshold - 1e-6)
        assert abs(first["world"] - t) < .001, (idx, t, first)
    with wave.open(str(recording), "rb") as w:
        rate, channels = w.getframerate(), w.getnchannels()
        assert w.getsampwidth() == 2 and sys.byteorder == "little"
        samples = array("h", w.readframes(w.getnframes()))
        duration = w.getnframes() / rate
    assert abs(duration - (info["stop"] - start)) < .10, "Use a real-time bounce, not a different clock"
    ms = []
    for k in range(int(duration * 1000)):
        chunk = samples[round(k*rate/1000)*channels:round((k+1)*rate/1000)*channels]
        ms.append(math.sqrt(sum(s*s for s in chunk) / len(chunk)) / 32768)
    assert max(map(abs, samples)) < 32767
    peaks = {}
    # The latch and hinge share a notification frame. The sustained swing
    # is assessed separately, away from the two short actuator transients.
    for i, name in ((0, "step"), (1, "hand"), (2, "latch"), (4, "spring"), (5, "stop")):
        stamp = (events[i][1] - start) * 1000
        best = max(range(round(stamp)-95, round(stamp)+96), key=ms.__getitem__)
        offset = best + .5 - stamp
        peaks[name] = dict(event_s=round(stamp/1000, 5), peak_rms=round(ms[best], 6),
                           peak_offset_ms=round(offset, 2))
        assert ms[best] > .001 and abs(offset) <= 65, (name, peaks[name])
    begin = round((events[3][1] - start) * 1000)
    friction = [sum(ms[begin+k:begin+k+100]) / 100 for k in (400, 550, 1050, 1200)]
    assert min(friction) > .001, friction
    return dict(complete=True, seconds=duration, rate=rate, channels=channels, peaks=peaks,
                swing_mean_rms=friction, sha256={p.name: sha(p) for p in (result, log, recording, Path(__file__))})


if __name__ == "__main__":
    data, log_path, out = map(Path, sys.argv[1:])
    summary = review(data, log_path)
    with out.open("x", encoding="utf8") as target:
        json.dump(summary, target, indent=2)
    print("I02 MIX_OK", summary["peaks"])
