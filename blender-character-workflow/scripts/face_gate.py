"""Two checkpoints for a new bilateral quad face. Python 3.10+ with NumPy, no mesh writes.
A returned structural report alone never authorizes detail work.
"""
from collections import defaultdict
from hashlib import sha256
import json
from math import dist, isfinite
from pathlib import Path
import runpy

audit = runpy.run_path(str(Path(__file__).with_name("topology_audit.py")))["audit"]
form = runpy.run_path(str(Path(__file__).with_name("form_check.py")))
flow = runpy.run_path(str(Path(__file__).with_name("cage_flow.py")))
RINGS = ("eye.L", "eye.R", "mouth")
CHAINS = ("jaw.L", "jaw.R")
VIEWS = ("front", "profile", "below", "oblique")
CHECKS = ("spacing", "poles", "normals", "intersections", "flow", "density", "motion")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def edge(a, b):
    return tuple(sorted((a, b)))


def links(path, closed):
    return [edge(i, j) for i, j in zip(path, path[1:] + (path[:1] if closed else []))]


def trace(faces, path, closed=False):
    """Find changes of edge row. Use an ordered path without repeated endpoints."""
    ids = list(path)
    need(len(ids) >= 3 and len(set(ids)) == len(ids), "Expected a simple ordered path")
    incident, adjacent = defaultdict(set), defaultdict(set)
    for k, f in enumerate(faces):
        for a, b in links(list(f), True):
            incident[a, b].add(k)
            adjacent[a].add(b)
            adjacent[b].add(a)
    need(all(e in incident for e in links(ids, closed)), "Path leaves mesh edges")
    walk = ids[-1:] + ids + ids[:1] if closed else ids
    switches, poles = [], []
    for a, b, c in zip(walk, walk[1:], walk[2:]):
        if len(adjacent[b]) != 4:
            poles.append(b)
        elif incident[edge(a, b)] & incident[edge(b, c)]:
            switches.append(b)
    return {"row_switches": switches, "irregular_vertices": poles}


def validate_paths(points, edges, paths, tol, corner):
    need(isfinite(tol) and tol > 0, "Invalid tolerance")
    need(set(paths) == set(RINGS + CHAINS), "Supply both eyes, mouth and both jaw paths")
    seen = set()
    for name, ids in paths.items():
        need(len(ids) >= 4 and len(ids) == len(set(ids)), name + " needs unique ordered IDs")
        need(all(type(i) is int and 0 <= i < len(points) for i in ids), name+" invalid ID")
        for e in links(ids, name in RINGS):
            need(e in edges, f"{name} missing edge {e}")
        overlap = seen.intersection(ids)
        need(not overlap or (name in CHAINS and overlap == {ids[0]}
             and ids[0] == paths["jaw.L"][0] == paths["jaw.R"][0]), "Overlapping paths")
        seen.update(ids)
    for name in CHAINS:
        ids = paths[name]
        need(type(corner) is int and 2 <= corner <= len(ids)-3,
             "Include the chin, approach, angle and at least two ascending spans")
        need(abs(points[ids[0]][0]) <= tol, "Start the jaw on the centerline")
        need(all(abs(points[i][0]) > tol for i in ids[1:]), "Jaw returned to midline")
    need(paths["jaw.L"][0] == paths["jaw.R"][0], "Weld the chin center")
    for name in ("eye.L","eye.R","jaw.L","jaw.R"):
        xs = [points[i][0] for i in paths[name][int(name.startswith("jaw")):]]
        need(min(xs)>tol or max(xs)<-tol, name+" crosses the centerline")
    for a,b in (("eye.L","eye.R"),("mouth","mouth"),("jaw.L","jaw.R")):
        need(len(paths[a]) == len(paths[b]), "Unequal paired path lengths")
        mirrored = []
        for i in paths[a]:
            x,y,z = points[i]
            hits = [j for j in paths[b] if dist((-x,y,z),points[j])<=tol]
            need(len(hits)==1, f"{a} has no unique match at {i}")
            mirrored.append(hits[0])
        if a in CHAINS:
            need(mirrored == paths[b], "Jaw samples do not correspond")
        else:
            need(set(links(mirrored,True)) == set(links(paths[b],True)), "Ring mismatch")
    return seen


def record_layout(file, points, edges, faces, paths, *, corner, tol, form_plan=None):
    """Checkpoint A. Pass the whole initial loose line mesh before any fill."""
    need(not list(faces), "Layout already has faces. Restart from the unfaced paths")
    points = [tuple(p) for p in points]
    paths = {k:list(v) for k,v in paths.items()}
    edges = {edge(*e) for e in edges}
    need(all(len(p)==3 and all(map(isfinite,p)) for p in points), "Invalid layout coordinates")
    seen = validate_paths(points,edges,paths,tol,corner)
    intended = {e for name,p in paths.items() for e in links(p,name in RINGS)}
    need(edges==intended and len(seen)==len(points), "Save only the initial path network before infill")
    need(form_plan is not None, "Record facial depth targets before bridging")
    form["validate"](form_plan)
    data = dict(form_plan=form_plan, points=points, paths=paths, corner=corner, tol=tol, edges=sorted(edges))
    with Path(file).open("x",encoding="utf8") as f:
        json.dump(dict(layout=data, sha256=digest(data)), f, indent=2)
    return digest(data)


def inspect_cage(file, points, edges, faces, *, remap=None, allowed_boundary=()):
    """Checkpoint B. Read the full mirror result before subdivision."""
    saved = json.loads(Path(file).read_text(encoding="utf8"))
    plan = saved["layout"]
    need(saved["sha256"] == digest(plan), "Layout changed after recording")
    original = plan["points"]
    points = [tuple(p) for p in points]
    edges = [tuple(e) for e in edges]
    faces = [tuple(f) for f in faces]
    ids = list(range(len(original))) if remap is None else list(remap)
    need(len(ids)==len(original)==len(set(ids)), "Incomplete layout map")
    need(all(type(i) is int and 0 <= i < len(points) for i in ids), "Invalid layout map")
    need(all(dist(p,points[i])<=plan["tol"] for p,i in zip(original,ids)),
         "Layout landmarks moved before cage review. Restore or replan")
    paths = {k:[ids[i] for i in v] for k,v in plan["paths"].items()}
    validate_paths(points,{edge(*e) for e in edges},paths,plan["tol"],plan["corner"])
    allowed_boundary=list(allowed_boundary)
    report = audit(points, faces, edges=edges, tol=plan["tol"],
                   allowed_boundary=allowed_boundary, rings={k:paths[k] for k in RINGS})
    need(report["structural_pass"], str(report["errors"]))
    report["paths"] = {}
    for k,p in paths.items():
        result = trace(faces,p,k in RINGS)
        need(not result["row_switches"], f"{k} changes rows at {result['row_switches']}")
        if k in CHAINS:
            need(not result["irregular_vertices"], f"{k} interrupted at {result['irregular_vertices']}")
        report["paths"][k] = result
    report["support"] = flow["inspect"](faces, paths)
    report["boundaries"]=[list(e) for e in allowed_boundary]
    report["spacing"]=form["quality"]["require"](points,faces)
    report["connectivity"]=digest([len(points),edges,faces])
    report["layout_sha256"] = saved["sha256"]
    report["cage_sha256"] = digest([points,edges,faces])
    report["form_plan"] = plan.get("form_plan")
    report["stage"] = "REVIEW_REQUIRED"
    return report


def require_review(report, views, checks, motion_file, *, skin=None, packet=None, ear_raw=None, response_file=None):
    """Require evidence before detail. The reviewer must actually inspect its content."""
    need(report.get("stage") == "REVIEW_REQUIRED" and report.get("structural_pass")
         and set(report.get("paths",{}))==set(RINGS + CHAINS), "Run inspect_cage first")
    need(set(report.get("support", {})) == set(RINGS) and
         all(report["support"][n].get("rows") for n in RINGS),
         "Recheck exterior support on this cage")
    evidence = {}
    notes = {}
    for name in VIEWS + CHECKS:
        item = (views if name in VIEWS else checks).get(name,{})
        note = item.get("finding")
        need(set(item)==({"finding","file"} if name in VIEWS else {"finding"}) and
             isinstance(note,str) and note.strip(),
             f"Unresolved or missing review for {name}")
        notes[name] = note
    for name in VIEWS + ("motion",):
        f = Path(motion_file if name=="motion" else views[name]["file"])
        need(f.is_file() and f.stat().st_size>0, f"Missing evidence for {name}")
        h = sha256(f.read_bytes()).hexdigest()
        need(h not in evidence.values(), "Provide distinct view and motion evidence")
        evidence[name] = h
    need(report.get("form_plan") and skin is not None and packet, "Missing planned depth or cage form review")
    interior=form["oral"]["geometry"](report["form_plan"],skin,packet)
    volume=form["assess"](report["form_plan"],skin,packet.get("patches"))
    volume["evidence"]=form["evidence"](packet,"cage",volume["surface"])
    need(report.get("spacing",{}).get("blocked") is False,"Missing cage quality check")
    ear_check=form["check_ears"](packet,report["form_plan"],ear_raw,head_hash=report["cage_sha256"])
    match=form["reference"]["check"](report["form_plan"],skin,ear_raw,packet,"cage")
    data=dict(interior=interior,match=match,support=report["support"],boundaries=report["boundaries"],stage="REVIEW_RECORDED", ear_check=ear_check, connectivity=report["connectivity"], volume=volume, ears=packet["ears"], cage=report["cage_sha256"],
                layout=report["layout_sha256"], findings=notes, evidence=evidence)
    result = form["adjudicate"](data,packet,response_file,"cage")
    result["support"] = report["support"]
    return result


def before_detail(receipt_file, file, points, edges, faces, *, views, checks,
                  motion_file, skin=None, packet=None, ear_raw=None, response_file=None, remap=None, allowed_boundary=()):
    """First call in the detail operation. Fail closed on absent or changed evidence."""
    receipt = json.loads(Path(receipt_file).read_text(encoding="utf8"))
    report = inspect_cage(file, points, edges, faces, remap=remap,
                          allowed_boundary=allowed_boundary)
    current = require_review(report, views, checks, motion_file, skin=skin, packet=packet, ear_raw=ear_raw, response_file=response_file)
    need(current["stage"]=="REVIEW_RECORDED" and current.get("independent"),"Independent review pending")
    need(receipt == current, "Cage or review changed. Repeat the affected checks")
    return current

