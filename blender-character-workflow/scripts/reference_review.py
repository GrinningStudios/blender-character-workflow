"""Precommitted image targets, paired lid checks and a per-asset review journal."""
from pathlib import Path
from hashlib import sha256
from math import dist, isfinite
import json

VIEWS = ("front","profile","oblique","below")
ART = {**dict.fromkeys(VIEWS,"overlay"), "likeness":"overlay", "blink":"closure",
       "regression":"changes", "flow":"closeups", "spacing":"closeups","density":"closeups"}

def need(ok, why):
    if not ok:
        raise ValueError(why)

def digest(data):
    return sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()

def vec(v,n):
    return isinstance(v,(list,tuple)) and len(v)==n and all(type(x) in (int,float) and isfinite(x) for x in v)

def validate(plan):
    specs=plan.get("targets",{})
    need(set(specs)==set(VIEWS),"Plan reference targets for all four views before layout")
    need(Path(plan.get("review_dir","")).is_absolute(),"Specify an absolute review_dir for this asset")
    need(type(plan.get("lid_gap")) in (int,float) and 0<plan["lid_gap"]<=.001,
         "Set maximum closed lid separation as a fraction of head height, at most 0.001")
    groups=set()
    for view,s in specs.items():
        rows=s["projection"]
        need(len(rows) in (2,3) and all(vec(r,4) for r in rows),"Invalid camera projection")
        u,v=rows[:2]
        need(any(abs(u[i]*v[j]-v[i]*u[j])>1e-14 for i,j in [(0,1),(1,2),(2,0)]),"Collapsed projection")
        need(len(s["sha256"])==64 and str(s["basis"]).strip(),"Identify reference and uncertainty")
        pts=s["points"]
        need(len(pts)>=4 and len({tuple(p["xy"]) for p in pts.values()})==len(pts),
             "At least four distinct reference points per view")
        for k,p in pts.items():
            need(vec(p["xy"],2) and vec(p["limits"],2) and 0<p["limits"][1]<=p["limits"][0],
                 "Plan positive cage and equal or tighter fitted pixel limits")
            groups.add(k.split(".")[0])
        need("jaw" in {k.split(".")[0] for k in pts},"Identify the jaw in "+view)
    required={"skull","eyes","cheek","mouth","nose","chin","jaw"}
    if plan["ear_mode"]!="none":required.add("ears")
    need(required<=groups,"Missing target regions "+str(sorted(required-groups)))
    need(len({digest(s["projection"]) for s in specs.values()})==4,"Repeated camera")

def project(rows,p):
    q=[sum(x*y for x,y in zip(r,(*p,1))) for r in rows]
    if len(q)==3:
        need(q[2]>0,"Target behind camera")
        return [q[0]/q[2],q[1]/q[2]]
    return q

def compare(plan,skin,ears,packet,phase,prior=None):
    """Use evaluated skin IDs and, for separate ears, mirrored raw ear IDs."""
    validate(plan)
    ids=packet.get("landmarks",{})
    need(set(ids)==set(VIEWS),"Supply measured landmark IDs in four views")
    old=prior and prior["errors"]
    errors={}; misses=[]; shared={}
    for view,s in plan["targets"].items():
        ref=Path(packet["files"]["ref_"+view])
        need(ref.is_file() and ref.stat().st_size and sha256(ref.read_bytes()).hexdigest()==s["sha256"],
             "Changed reference "+view)
        need(set(ids[view])==set(s["points"]),"Missing landmarks in "+view)
        used=set()
        for k,p in s["points"].items():
            idx=ids[view][k]
            ear=k.split(".")[0]=="ears" and plan["ear_mode"]=="separate"
            points=ears[0] if ear else skin[0]
            need(type(idx) is int and 0<=idx<len(points) and (ear,idx) not in used,"Invalid or recycled landmark")
            need(shared.setdefault(k,(ear,idx))==(ear,idx),"Inconsistent cross-view landmark "+k)
            used.add((ear,idx))
            xy=project(s["projection"],points[idx])
            err=dist(xy,p["xy"])
            cap=p["limits"][int(phase=="fitted")]
            label=view+"/"+k
            errors[label]=dict(px=err,xy=xy,limit=cap)
            if err>cap:misses.append(f"{label} {err:.2f}>{cap:.2f}px")
    anchors=digest([ids,skin[1],packet["lid_pairs"]])
    if prior:
        need(anchors==prior["anchors"],"Changed landmark IDs, lid samples or evaluated connectivity. Recheck the cage")
    changes={k:v["px"]-old[k]["px"] for k,v in errors.items()} if old else {}
    return dict(errors=errors,anchors=anchors,misses=misses,change_from_cage=changes)

def closure(plan,skin,packet, motion=None):
    # File contains the bare evaluated skin vertex array at the two poses.
    samples=json.loads(Path(packet["files"]["lid_samples"]).read_text(encoding="utf-8-sig"))
    need(samples.get("neutral")==digest(skin),"Stale blink geometry")
    sets=[skin[0],samples["half"],samples["full"]]
    need(all(len(v)==len(skin[0]) for v in sets),"Blink vertex count changed")
    pairs=packet["lid_pairs"]
    need(set(pairs)=={"L","R"},"Check both eyes")
    worst=0; used=set()
    adjacency={tuple(sorted((a,b))) for f in skin[1] for a,b in zip(f,f[1:]+f[:1])}
    failures=[]
    for side,rows in pairs.items():
        widest=residual=0
        need(len(rows)>=5,"Pair inner through outer lid samples on "+side)
        for pair,nxt in zip(rows,rows[1:]):
            need(all(tuple(sorted(edge)) in adjacency for edge in zip(pair,nxt)),
                 "Sample adjacent lid vertices in order without gaps")
        for a,b in rows:
            for i in (a,b):
                need(type(i) is int and 0<=i<len(skin[0]) and i not in used,"Invalid lid pair")
                used.add(i)
                need(all(vec(v[i],3) for v in sets),"Bad lid sample")
            need(skin[0][a][0]*skin[0][b][0]>0 and (skin[0][a][0]>0)==(side=="L"),"Wrong eye")
            need(all(v[a][2]>=v[b][2] for v in sets),"Crossed eyelids")
            gaps=[dist(v[a],v[b])/plan["unit"] for v in sets]
            need(gaps[0]>plan["lid_gap"] and gaps[0]>gaps[1]>gaps[2],"Lids must approach through half blink")
            worst=max(worst,gaps[2])
            widest=max(widest,gaps[0])
            residual=max(residual,gaps[2])
        if residual>min(plan["lid_gap"],widest*.005):
            failures.append(f"{side} retains {residual/widest:.2%} of open span")
    need(not failures,"Unclosed eyelids. Inspect bare lids and eye exposure. "+", ".join(failures))
    if motion is not None:
        import runpy
        diagnostic=runpy.run_path(str(Path(__file__).with_name("eye_motion.py")))
        motion.update(diagnostic["blink"](sets,pairs,adjacency))
    return worst

def check(plan,skin,ears,packet,phase,prior=None):
    report=compare(plan,skin,ears,packet,phase,prior)
    need(not report["misses"],"Reference mismatch. Refit or reroute: "+", ".join(report["misses"]))
    report["blink_motion"]={}
    report["full_gap"]=closure(plan,skin,packet,report["blink_motion"])
    report["review_dir"]=plan["review_dir"]
    return report

def decisions(events):
    """Track independent decisions and regressions across revisions."""
    last={}
    failed=set()
    result=[]
    for event in events:
        phase=event["phase"]
        states={k:v["decision"] for k,v in event["items"].items()}
        need(phase in ("cage","fitted") and states and set(states.values())<=
             {"accept","reject","uncertain"},"Invalid review")
        previous=last.setdefault(phase,{})
        rejected=sorted(k for k,v in states.items() if v=="reject")
        uncertain=sorted(k for k,v in states.items() if v=="uncertain")
        regressions=[k for k in rejected if previous.get(k)=="accept"]
        causes=event.get("causes",{})
        need(isinstance(causes,dict) and set(causes)==set(regressions),
             "Identify the repair behind each new regression in causes: "+str(regressions))
        for parent in causes.values():
            need(isinstance(parent,str) and (parent=="root" or (phase,parent) in failed),
                 "Name the earlier failure or root for an unrelated regression")
        failed.update((phase,k) for k in rejected)
        previous.update({k:v for k,v in states.items() if v!="uncertain"})
        passed=not event["blocking"] and not rejected and not uncertain
        result.append(dict(phase=phase,revision=event["revision"],passed=passed,
                           rejected=rejected,uncertain=uncertain,regressions=regressions,causes=causes))
    return result

def feedback(folder,revision,message_id,text):
    """Keep the owner's original feedback once, with its source ID."""
    need(any(row["response"]["revision"]==revision for row in history(folder)),"Unknown review")
    need(isinstance(message_id,str) and message_id.strip() and isinstance(text,str) and text.strip(),
         "Preserve the owner's actual message and ID")
    body=dict(revision=revision,message_id=message_id,text=text)
    with (Path(folder)/("owner-"+digest(message_id.strip())+".json")).open("x",encoding="utf8") as f:
        json.dump(dict(body=body,digest=digest(body)),f,indent=2)

def summary(folder):
    entries=list(history(folder))
    events=[row["response"] for row in entries]
    for path in Path(folder).glob("owner-*.json"):
        record=json.loads(path.read_text(encoding="utf8"))
        body=record["body"]
        need(record["digest"]==digest(body) and path.stem=="owner-"+digest(body["message_id"].strip())
             and any(e["revision"]==body["revision"] for e in events),"Invalid owner entry")
    lines=["Independent geometry reviews"]
    for row,event in zip(decisions(events),events):
        state="passed" if row["passed"] else "blocked"
        lines.append(f"{row['phase']} {row['revision'][:12]} {state}")
        for key in ("rejected","uncertain","regressions"):
            if row[key]:
                lines.append("  "+key+"  "+", ".join(row[key]))
        lines.extend("  "+str(reason) for reason in event["blocking"])
    if not events:
        lines.append("Awaiting independent review")
    return "\n".join(lines)

def history(folder):
    root=Path(folder)
    root.mkdir(parents=True,exist_ok=True)
    prev=None
    for i,path in enumerate(sorted(root.glob("review-*.json")),1):
        row=json.loads(path.read_text(encoding="utf8"))
        need(path.name==f"review-{i:06}.json" and row["previous"]==prev and
             row["digest"]==digest([prev,row["response"],row["geometry"]]),"Review history changed")
        prev=row["digest"]
        yield row

def current(folder,revision,independent):
    rows=[row["response"] for row in history(folder) if row["response"]["phase"]=="cage"]
    need(rows and rows[-1]["revision"]==revision and digest(rows[-1])==independent,
         "Missing or superseded independent cage record")

def record(folder,response,geometry):
    root=Path(folder)
    events=[]; prev=None; seen=None
    for i,row in enumerate(history(folder),1):
        prev=row["digest"]
        old=row["response"]
        if old["revision"]==response["revision"]:
            need(old==response and geometry==row["geometry"],"Review changed. Preserve the original and resubmit")
            seen=i
        if old["phase"]==response["phase"] and old["revision"]!=response["revision"] and seen is None:
            rejected={k for k,v in old["items"].items() if v["decision"]=="reject"}
            same=row["geometry"]["model"]==geometry["model"]
            if rejected and rejected<={"motion","blink","oral_clearance"}:
                same=same and row["geometry"]["poses"]==geometry["poses"]
            if not same:
                events.append(old)
                continue
            need(not rejected,
                 "A rejected shape needs a geometry repair before a new review")
        events.append(old)
    if seen is None:
        decisions(events+[response])
        row=dict(previous=prev,response=response,geometry=geometry,digest=digest([prev,response,geometry]))
        with (root/f"review-{len(events)+1:06}.json").open("x",encoding="utf8") as f:
            json.dump(row,f,indent=2,allow_nan=False)
        events.append(response)
        seen=len(events)
    need(not any(e["phase"]==response["phase"] for e in events[seen:]),"Superseded review")
    return decisions(events[:seen])[-1]

if __name__=="__main__":
    import sys
    print(summary(sys.argv[1]))

