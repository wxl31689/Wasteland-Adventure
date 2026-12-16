"""Check the UE submix recording for three independent metal attacks, without third-party libraries."""
import array
import json
import math
from pathlib import Path
import sys
import wave

def check(path):
    with wave.open(str(path),'rb') as f:
        assert f.getsampwidth()==2
        rate=f.getframerate()
        data=array.array('h',f.readframes(f.getnframes()))[::f.getnchannels()]
    assert data and max(map(abs,data))>0,'Silent capture'
    # Look for the two upper partials of the tray, rejecting the impact thump.
    size=round(.01*rate)
    templates=[[fn(w*j/rate) for j in range(size)] for w in (8781,15412)
               for fn in (math.sin,math.cos)]
    energy=[]
    for i in range(0,len(data)-size,size):
        chunk=data[i:i+size]
        energy.append(sum(sum(x*y for x,y in zip(chunk,t))**2 for t in templates)**.5/size)
    peaks=[]
    for i in sorted(range(len(energy)),key=energy.__getitem__,reverse=True):
        if all(abs(i-j)>18 for j in peaks) and energy[i]>max(energy)*.24:
            peaks.append(i)
    times=[round(i*size/rate,3) for i in sorted(peaks)]
    intervals=[round(b-a,3) for a,b in zip(times,times[1:])]
    print(json.dumps(dict(recording=path.name,rate=rate,metal_seconds=times,intervals=intervals)))
    assert len(times)==3 and abs(intervals[0]-.38)<.04 and abs(intervals[1]-.26)<.04,'Unexpected impact spacing'

if __name__=='__main__':
    check(Path(sys.argv[1]))