"""Facial depth checks for front-facing, upright heads. Blender local axes X right, -Y forward, Z up."""
import json, runpy
from hashlib import sha256
from math import isfinite
from pathlib import Path

oral=runpy.run_path(str(Path(__file__).with_name("oral_gate.py")))
reference=runpy.run_path(str(Path(__file__).with_name("reference_review.py")))
quality=runpy.run_path(str(Path(__file__).with_name("quad_quality.py")))

def need(ok, why):
    if not ok:
        raise ValueError(why)

def stamp(data):
    return sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()

def sample(points, triangles, probes, *, patches=None, trace=None):
    """Nearest front surface at (x,z) on the isolated skin. No interpolation across gaps."""
    import numpy as np
    p=np.asarray(points,float)
    t=np.asarray(triangles)
    need(p.ndim==2 and p.shape[1]==3 and np.isfinite(p).all(), "Bad surface")
    need(t.ndim==2 and t.shape[1]==3 and len(t)>0 and t.dtype.kind in "iu" and t.min()>=0 and t.max()<len(p), "Bad triangles")
    a,b,c=p[t].transpose(1,0,2)
    u,v=b-a,c-a
    det=u[:,0]*v[:,2]-v[:,0]*u[:,2]
    valid=det!=0
    den=np.where(valid,det,1)
    result={}
    for name,(x,z) in probes.items():
        dx,dz=x-a[:,0],z-a[:,2]
        i=(dx*v[:,2]-dz*v[:,0])/den
        j=(dz*u[:,0]-dx*u[:,2])/den
        ok=valid & (i>=-1e-8) & (j>=-1e-8) & (i+j<=1+1e-8)
        need(ok.any(), "Missing skin hit at "+name)
        depths=a[:,1]+i*u[:,1]+j*v[:,1]
        index=int(np.flatnonzero(ok)[np.argmin(depths[ok])])
        if trace is not None:
            trace[name]=dict(triangle=index,vertices=t[index].tolist(),xyz=[x,float(depths[index]),z])
        if patches is not None:
            need(index in patches.get(name,()),"Probe outside intended exterior skin patch at "+name)
        result[name]=float(-depths[index])
    return result

def surface(obj):
    """Use the neutral, evaluated skin alone, including mirror and subdivision."""
    import bpy
    ref=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=ref.to_mesh()
    try:
        m.calc_loop_triangles()
        return [tuple(v.co) for v in m.vertices], [tuple(f.vertices) for f in m.loop_triangles]
    finally:
        ref.to_mesh_clear()

BANDS=("brow","cheek","mouth","chin","midface")
REGIONS=("skull","temple","cheek","eyes","nose","mouth","chin","jaw","neck","ears","spacing","motion")

def validate(plan):
    """Targets use local distances, normalized by one fixed reference length."""
    need(type(plan["owner_required"]) is bool,"Set owner review scope")
    need(plan.get("ear_mode") in ("none","separate","integrated"), "State ear construction before layout")
    oral["scope"](plan)
    reference["validate"](plan)
    length=plan["unit"]
    need(isfinite(length) and length>0, "Choose reference scale")
    need(str(plan.get("alignment") or "").strip(),"Record camera alignment")
    for name in BANDS:
        spec=plan[name]
        xyz=spec["xz"]
        need(len(xyz)==3 and all(len(q)==2 and all(map(isfinite,q)) for q in xyz),"Need three front samples per band")
        axis=1 if name in ("chin","midface") else 0
        a,b,c=[q[axis] for q in xyz]
        need((b-a)*(c-b)>0 and len({q[1-axis] for q in xyz})==1, "Use ordered horizontal cuts and a vertical chin cut")
        need(str(spec.get("source") or "").strip(), "State evidence and uncertainty for "+name)
        for key in ("fall","bow"):
            lo,hi=spec[key]
            need(isfinite(lo) and isfinite(hi) and lo<hi,"Invalid target interval")
    spec=plan["chin"]
    need(spec.get("profile") in ("recess_pad","other"),"Plan the chin section from the design")
    if spec["profile"]=="recess_pad":
        a,b,c=[p[1] for p in spec["xz"]]
        need(spec["lip_z"]>a>b>c and isfinite(spec["turn_min"]) and spec["turn_min"]>0,
             "Order probes lip, recess, pad, underside and use positive resolution")
    else:
        need(isinstance(spec.get("exception"),str) and spec["exception"].strip(),"Explain alternate profile")
    prior=plan["rejected_depth"]
    if prior is not None:
        band,key=prior["band"],prior["metric"]
        need(band in BANDS and key in ("fall","bow"), "Name a failed depth measurement")
        lo,hi=plan[band][key]
        y,err=prior["value"],prior["uncertainty"]
        need(isfinite(y) and isfinite(err) and err>=0 and (y+err<lo or y-err>hi),
             "Rejected depth still inside target or within its uncertainty")
    return stamp(plan)

def measure(plan, mesh, *, patches=None, trace=None):
    """Signed end-to-end fall and middle relief above the end chord."""
    validate(plan)
    probes={k+str(i):q for k in BANDS for i,q in enumerate(plan[k]["xz"])}
    hits=sample(*mesh,probes,patches=patches,trace=trace)
    values={}
    for k in BANDS:
        band=plan[k]
        a,b,c=[hits[k+str(i)] for i in range(3)]
        l,m,r=[v[int(k in ("chin","midface"))] for v in band["xz"]]
        values[k]={"fall":(a-c)/plan["unit"],"bow":(b-a-(c-a)*(m-l)/(r-l))/plan["unit"]}
    return values

def assess(plan, mesh, patches):
    need(isinstance(patches,dict) and patches,'Identify exterior skin patches')
    values=measure(plan,mesh,patches=patches)
    fails=[k+"."+key for k,row in values.items() for key,y in row.items()
           if not plan[k][key][0]<=y<=plan[k][key][1]]
    need(not fails,"Outside planned depth range: "+", ".join(fails))
    return dict(surface=stamp(mesh), measured=values, chin_turn=chin(plan,mesh,patches))

def evidence(packet, phase, surface_hash):
    """Verify review coverage and files. No automatic visual judgment."""
    need(isinstance(packet.get("builder"),str) and packet["builder"].strip(), "Identify builder")
    need(packet["phase"]==phase and packet["surface"]==surface_hash, "Wrong phase or changed surface")
    need(packet.get("blocking")==[], "Unresolved visual veto")
    need(packet.get("ears") in ("present","absent by design"),"Identify ear scope")
    required=set(REGIONS)
    if packet["ears"]=="absent by design": required.remove("ears")
    def notes(items):
        notes=[]
        for key in sorted(required):
            row=items[key]
            need(set(row)=={"finding"},"Builder supplies observations only for "+key)
            note=row.get("finding")
            need(isinstance(note,str) and note.strip(), "Review "+key)
            notes.append(note.strip())
        need(len(set(notes))==len(notes),"Repeated review findings")
    notes(packet["regions"])
    need("closeups" in packet["files"],"Missing bare cage close-ups")
    files={}
    for key in ("overlay","changes","closure","lid_samples","closeups","sections","turn","reverse","underside","wire","motion","comparison"):
        need(key in packet["files"],"Missing evidence "+key)
        p=Path(packet["files"][key])
        need(p.is_file() and p.stat().st_size>0,"Missing "+key)
        files[key]=sha256(p.read_bytes()).hexdigest()
    for key,path in packet["files"].items():
        if key not in files and key!="attachment" and not key.startswith("ref_"):
            p=Path(path)
            need(p.is_file() and p.stat().st_size,"Missing additional evidence "+key)
            files[key]=sha256(p.read_bytes()).hexdigest()
    if packet["ears"]=="present":
        source=Path(packet["files"]["attachment"])
        need(source.is_file() and source.stat().st_size>0,"Missing ear comparison")
        files["attachment"]=sha256(source.read_bytes()).hexdigest()
    need(len(set(files.values()))==len(files),"Repeated form evidence")
    return stamp([packet,files])

def record_bare(filename,raw):
    """Snapshot the verified unsubdivided scalp before adding separate ears."""
    points,edges,faces=raw
    quality["require"](points,faces)
    with Path(filename).open("x",encoding="utf8") as f:
        json.dump(dict(scalp=stamp(raw),points=points),f)

def check_ears(packet,plan,ear_raw,*,head_hash=None,previous=None):
    mode=plan["ear_mode"]
    if mode=="none":
        need(packet["ears"]=="absent by design" and ear_raw is None,"Ear scope mismatch")
        return dict(mode=mode)
    need(packet["ears"]=="present","Missing planned ears")
    if mode=="integrated":
        need(ear_raw is None,"Use the entire connected head including ears")
        return dict(mode=mode)
    need(mode=="separate" and ear_raw is not None,"Supply both mirrored ear shells before subdivision")
    v,e,f=ear_raw
    spacing=quality["require"](v,f)
    audit=runpy.run_path(str(Path(__file__).with_name("topology_audit.py")))["audit"]
    ear_audit=audit(v,f,edges=e,tol=plan["unit"]*1e-6)
    need(ear_audit["structural_pass"],"Ear symmetry or topology failed: "+str(ear_audit["errors"]))
    topology=stamp([len(v),e,f])
    if previous is None:
        bare=json.loads(Path(packet["bare_file"]).read_text(encoding="utf8"))
        need(bare["scalp"]==head_hash, "Head changed during separate ear work. Isolate the change and review the bare skull again")
    else:
        need(topology==previous.get("topology"),"Ear wiring changed since cage review")
    return dict(mode=mode,raw=stamp(ear_raw),spacing=spacing,topology=topology)

def adjudicate(data, packet, response_file, phase):
    """Bind an independently produced report to exactly this geometry and evidence."""
    items=set(REGIONS) | {"front","profile","oblique","below","poles","normals","intersections","flow","density"}
    if packet["ears"]=="absent by design":items.remove("ears")
    artifacts=dict(reference["ART"])
    artifacts.update(data["interior"]["artifacts"])
    items.update(artifacts)
    revision=stamp(data)
    if response_file is None:
        return dict(stage="AWAITING_INDEPENDENT_REVIEW", phase=phase, revision=revision,
                    required=sorted(items), evidence=packet["files"], measurements=data["match"],
                    interior=data["interior"])
    response=json.loads(Path(response_file).read_text(encoding="utf-8-sig"))
    reviewer=response.get("reviewer")
    need(isinstance(reviewer,str) and reviewer.strip() and
         reviewer.strip().casefold()!=packet["builder"].strip().casefold(), "Independent reviewer required")
    need(response.get("revision")==revision and response.get("phase")==phase, "Stale review")
    need(isinstance(response.get("blocking"),list) and set(response.get("items",{}))==items,"Incomplete or disputed review")
    notes=set()
    for k in sorted(items):
        entry=response["items"][k]
        need(set(entry)=={"decision","observation","artifact"} and entry["decision"] in ("accept","uncertain","reject"),
             "Missing, uncertain or failed judgment on "+k)
        note=entry["observation"]
        need(isinstance(note,str) and note.strip() and note.strip().casefold() not in notes,
             "Missing or repeated observation on "+k)
        notes.add(note.strip().casefold())
        if k in artifacts:
            need(entry["artifact"]==artifacts[k],"Inspect "+artifacts[k]+" for "+k)
        need(entry["artifact"] in packet["files"], "Unreferenced evidence for "+k)
    geometry=dict(model=stamp([data.get("cage",data.get("raw")),data["ear_check"].get("raw"),data.get("parts"),
                    packet["surface"],data["interior"]["meshes"]]),poses=stamp(json.loads(Path(packet["files"]["lid_samples"]).read_text(encoding="utf-8-sig"))))
    if "oral_clearance" in artifacts:
        geometry["poses"]=stamp([geometry["poses"],sha256(Path(packet["files"]["oral_poses"]).read_bytes()).hexdigest()])
    decision=reference["record"](data["match"]["review_dir"],response,geometry)
    print(reference["summary"](data["match"]["review_dir"]))
    need(decision["passed"],"Unresolved review. Correct the problem and recheck all views")
    return dict(data, review=decision, independent=stamp(response), reviewed=revision, reviewer=reviewer)

def chin(plan,mesh,patches):
    """Follow the actual lip, recess, chin pad and underside in order."""
    spec=plan["chin"]
    if spec["profile"]=="other":
        need(isinstance(spec.get("exception"),str) and spec["exception"].strip(),
             "Cite distinct design evidence for another chin shape")
        return {}
    x,z=spec["xz"][0]
    q={"lower_lip":[x,spec["lip_z"]]}
    q.update({"chin"+str(i):p for i,p in enumerate(spec["xz"])})
    d=sample(*mesh,q,patches=patches)
    depths=list(d.values())
    steps=[(a-b)/plan["unit"] for a,b in zip(depths,depths[1:])]
    need(min(steps[0],-steps[1],steps[2])>=spec["turn_min"],
         "Chin profile needs a recess, forward pad and underside return")
    return d

def fitted(plan_file, mesh, packet, *, parts, raw=None, ear_raw=None, response_file=None):
    """Create a candidate for independent review. Include visible accessories in parts."""
    doc=json.loads(Path(plan_file).read_text(encoding="utf8"))
    need(stamp(doc["layout"])==doc["sha256"],"Changed plan")
    need(doc["layout"].get("form_plan"),"Legacy layout lacks a depth plan. Diagnostic only")
    receipt=json.loads(Path(packet["cage_review"]).read_text(encoding="utf8"))
    need(isinstance(receipt.get("interior"),dict),"Missing mouth interior review. Recheck cage before fitting")
    interior=oral["geometry"](doc["layout"]["form_plan"],mesh,packet,previous=receipt["interior"])
    need(receipt.get("stage")=="REVIEW_RECORDED" and receipt.get("layout")==doc["sha256"]
         and receipt.get("volume",{}).get("evidence"), "Missing matching cage review")
    need(raw is not None and receipt.get("independent"),"Missing raw cage or independent cage review")
    points,edges,faces=raw
    need(stamp([len(points),edges,faces])==receipt.get("connectivity"), "Cage connectivity changed")
    support = receipt.get("support", {})
    need(set(support) == {"eye.L", "eye.R", "mouth"} and all(s.get("rows") for s in support.values()),
         "Recheck legacy cage for exterior strips before fitting")
    spacing=quality["require"](points,faces)
    data=assess(doc["layout"]["form_plan"],mesh,packet.get("patches"))
    data.update(interior=interior,cage_review=stamp(receipt), raw=stamp(raw), spacing=spacing, support=support)
    need(isinstance(parts,dict) and all(isinstance(k,str) and k for k in parts), "Supply evaluated accessory meshes")
    need(packet["ears"]==receipt["ears"], "Ear scope changed")
    data["ear_check"]=check_ears(packet,doc["layout"]["form_plan"],ear_raw,previous=receipt["ear_check"])
    if data["ear_check"]["mode"]=="separate": need("ears" in parts and len(parts["ears"][0])>0, "Missing ear surface")
    if data["ear_check"]["mode"]!="separate": need("ears" not in parts,"Separate ears undeclared")
    audit=runpy.run_path(str(Path(__file__).with_name("topology_audit.py")))["audit"]
    need("boundaries" in receipt,"Recheck legacy cage")
    report=audit(points,faces,edges=edges,tol=doc["layout"]["tol"],allowed_boundary=receipt["boundaries"])
    need(report["structural_pass"],"Fitted symmetry or topology failed: "+str(report["errors"]))
    need(receipt.get("match") and receipt.get("review",receipt.get("score",{})).get("passed"),"Recheck legacy cage with likeness and closure evidence")
    reference["current"](doc["layout"]["form_plan"]["review_dir"],receipt["reviewed"],receipt["independent"])
    data["match"]=reference["check"](doc["layout"]["form_plan"],mesh,ear_raw,packet,"fitted",receipt["match"])
    data.update(parts=stamp(parts),layout=doc["sha256"],
                evidence=evidence(packet,"fitted",data["surface"]),stage="AWAITING_REVIEW")
    result=adjudicate(data,packet,response_file,"fitted")
    if response_file is None:return dict(result, support=support)
    return dict(result, revision=stamp(result))

def before_paint(plan_file, mesh, packet, *, parts, review, raw=None, ear_raw=None, response_file=None):
    need(response_file is not None,"Require fitted review")
    doc=json.loads(Path(plan_file).read_text(encoding="utf8"))
    need(stamp(doc["layout"])==doc["sha256"],"Changed plan")
    plan=doc["layout"]["form_plan"]
    need(oral["scope"](plan)[0]!="study","A topology study cannot advance to UVs, paint or rigging")
    result=fitted(plan_file,mesh,packet,parts=parts,raw=raw,ear_raw=ear_raw,response_file=response_file)
    if json.loads(Path(plan_file).read_text(encoding="utf8"))["layout"]["form_plan"]["owner_required"]:
        need(review.get("role")=="owner","Wait for owner approval")
    need(review.get("revision")==result["revision"],"Stale or absent independent review")
    need(review.get("role") in ("owner","independent") and review.get("reviewer","").strip()
         and review["reviewer"].strip().casefold()!=packet["builder"].strip().casefold(),"Self-review is insufficient")
    need(review.get("decision")=="accept" and review.get("blocking")==[], "Unresolved reviewer objection")
    record=Path(review["record"])
    need(record.is_file() and record.stat().st_size>0, "Save the actual review")
    return result["revision"]
