"""Recompute coverage and metering without a model or a network connection. Python 3.10+."""
from pathlib import Path
from collections import Counter
import hashlib
import csv
ROOT=Path(__file__).resolve().parent
def read(name):
    with (ROOT/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
events=read("events.csv")
calls=read("calls.csv")
assert hashlib.sha256((ROOT/"source.mp4").read_bytes()).hexdigest()=="942d197c1704198ea72f2e6a238969bb15d4c5d616fbe45697e0c4e76fb9fea7"
assert len(events)==43 and [int(r["id"]) for r in events]==list(range(1,44))
assert {v['group'] for v in read("summary.csv")}=={v['group'] for v in calls}=={"A","B","C","C2"}
for ref in read("summary.csv"):
    g=ref["group"]
    group=sorted([x for x in calls if x["group"]==g],key=lambda x:int(x["offset_ms"]))
    frames=[]
    active=end=0
    for c in group:
        start=int(c["offset_ms"])
        last=start+int(c["duration_ms"])
        active+=max(0,last-max(start,end))
        end=max(last,end)
        indices=list(map(int,c["image_indices"].split()))
        assert len(indices)==int(c["pictures"])
        assert all(0<=i<2195 for i in indices)
        frames.extend(indices)
    total=lambda key:sum(int(x[key]) for x in group)
    result=dict(calls=len(group),unique=len(set(frames)),pictures=len(frames),tokens=total("total"),request_ms=total("duration_ms"),active_ms=active)
    if g in ("B","C","C2"):
        pages=sorted((list(map(int,c["image_indices"].split())) for c in group if c["stage"]=="observe"),key=lambda a:a[0])
        expected=list(range(0,2195,10))
        assert pages==[expected[i:i+29] for i in range(0,len(expected),29)]
        assert sum(1 for c in group if c['stage']=='write')==1
    if g in ("A","B","C","C2"):
        values=Counter(x[g] for x in events)
        assert set(values)<=set("FPXM")
        result.update({k:values[k] for k in "FPXM"})
    assert all(v==int(ref[k]) for k,v in result.items()),(g,ref,result)
    print(g,result)
for a,b in [("B","C"),("B","C2"),("C","C2")]:
    old,new=({x['id'] for x in events if x[y]=='F'} for y in (a,b))
    print(a,"to",b,"kept",len(old&new),"gained",sorted(new-old,key=int),"lost",sorted(old-new,key=int))

# The two neighboring samples in the worked example must be in the same observation request.
for g in ("B","C","C2"):
    images=[x["image_indices"].split() for x in calls if x["group"]==g and x["stage"]=="observe"]
    assert [p for p in images if "810" in p and "820" in p]==[list(map(str,range(580,870,10)))]
for n in (3,5,6,7):
    assert events[n-1]['C']=='P' and events[n-1]['B']=='F'
assert round(sum((int(row["C2"]=='F')-int(row["B"]=='F')) for row in events)/len(events)*100,1)==11.6
