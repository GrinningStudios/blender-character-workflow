"""Mouth geometry checkpoint. Read-only scene access, never imports a model.
Run inside Blender for production verification. A path plan alone needs no bpy.
"""
from hashlib import sha256
import json
from pathlib import Path

ROLES = ("lining", "upper_teeth", "lower_teeth", "upper_gum", "lower_gum", "tongue")
ART = {"oral_anatomy":"oral_cutaway", "oral_clearance":"oral_poses"}


def require(ok, message):
    if not ok:
        raise ValueError("Mouth interior: " + message)


def digest(data):
    return sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def scope(plan):
    """Only an explicit brief can narrow a full head. Missing scope defaults full."""
    mode=plan.get("oral_mode","complete")
    require(mode in ("complete","study","limited"), "unknown oral_mode")
    omitted=plan.get("oral_omit",[])
    require(isinstance(omitted,list) and all(i in ROLES for i in omitted)
            and len(omitted)==len(set(omitted)), "invalid oral_omit list")
    require(bool(omitted)==(mode=="limited"), "only limited briefs may omit named parts")
    if mode!="complete":
        quote=plan.get("oral_instruction")
        require(isinstance(quote,str) and quote.strip(), "record the user's exact scope instruction before layout")
    return mode, tuple(k for k in ROLES if k not in omitted) if mode!="study" else ()


def evidence(plan, packet):
    mode, roles=scope(plan)
    files=packet.get("files",{})
    items=dict(ART) if roles else {}
    if roles:
        project=Path(files.get("project",""))
        require(project.suffix.lower()==".blend" and project.is_file() and project.stat().st_size>0,
                "include the saved geometry Blender file in files.project")
    if mode!="complete":
        path=Path(files.get("oral_brief",""))
        require(path.is_file() and plan["oral_instruction"].strip() in path.read_text(encoding="utf-8-sig"),
                "include the actual brief with the quoted limitation in files.oral_brief")
        items["oral_scope"]="oral_brief"
    for key in set(items.values())-{"oral_brief"}:
        path=Path(files.get(key,""))
        require(path.is_file() and path.stat().st_size>0, "missing visual evidence "+key)
        with path.open("rb") as f:
            require(f.read(8)==b"\x89PNG\r\n\x1a\n" and f.read(8)[4:]==b"IHDR",
                    key+" must be a PNG comparison, not a measurement log")
    return items


def geometry(plan, skin, packet, *, previous=None):
    mode, roles=scope(plan)
    config=packet.get("oral",{})
    if roles:
        require(isinstance(config,dict) and isinstance(config.get("head"),str)
                and config["head"] and isinstance(config.get("sources"),dict),
                "identify the actual head and oral meshes in packet.oral. Clearance samples alone cannot replace "
                +", ".join(roles))
        sources=config["sources"]
        missing=[k for k in roles if not sources.get(k)]
        require(not missing, "missing geometry for "+", ".join(missing))
        require(set(sources)==set(roles), "sources disagree with the recorded scope")
    items=evidence(plan,packet)
    report=dict(mode=mode, required=list(roles), artifacts=items, meshes={})
    if mode!="complete":
        report["instruction"]=plan["oral_instruction"]
        report["brief_hash"]=sha256(Path(packet["files"]["oral_brief"]).read_bytes()).hexdigest()
    if roles:
        report["meshes"]=inspect_scene(config,skin,plan["unit"])
    if previous is not None:
        require(isinstance(previous,dict) and all(report.get(k)==previous.get(k)
                for k in ("mode","required","instruction","brief_hash")), "scope changed since cage review")
        require({k:v["topology"] for k,v in report["meshes"].items()}==
                {k:v["topology"] for k,v in previous.get("meshes",{}).items()},
                "interior connectivity or assignments changed. Renew the cage review")
    return report


def inspect_scene(config,skin,unit):
    try:
        import bpy
    except ImportError:
        raise ValueError("Mouth interior: run this checkpoint inside Blender on the current scene") from None
    import numpy as np
    view=bpy.context.view_layer
    view.update()
    dg=bpy.context.evaluated_depsgraph_get()
    def lookup(name):
        require(isinstance(name,str) and name.strip(), "use actual mesh object names")
        ob=view.objects.get(name)
        require(ob is not None and ob.type=="MESH" and ob.visible_get() and not ob.hide_render,
                "missing, hidden or non-mesh source "+name)
        return ob.evaluated_get(dg)
    head=lookup(config["head"])
    inverse=head.matrix_world.inverted()
    cache={}
    def extract(name):
        if name in cache:
            return cache[name]
        ob=lookup(name)
        mesh=ob.to_mesh()
        try:
            mesh.calc_loop_triangles()
            if name==config["head"]:
                pts=[tuple(v.co) for v in mesh.vertices]
                tris=[tuple(t.vertices) for t in mesh.loop_triangles]
                require(digest([pts,tris])==digest(skin),"declared head differs from evaluated skin")
            else:
                matrix=inverse @ ob.matrix_world
                pts=[tuple(matrix @ v.co) for v in mesh.vertices]
            result=(np.asarray(pts,float), [tuple(p.vertices) for p in mesh.polygons])
            cache[name]=result
            return result
        finally:
            ob.to_mesh_clear()
    points,_=extract(config["head"])
    box_min,box_max=points.min(axis=0),points.max(axis=0)
    used=set()
    signatures=set()
    result={}
    for role,entries in sorted(config["sources"].items()):
        require(isinstance(entries,list) and entries, "supply a nonempty list of objects or face selections for "+role)
        topology=[]
        samples=[]
        for entry in entries:
            if isinstance(entry,str):
                name,indices=entry,None
            else:
                require(isinstance(entry,dict) and set(entry)=={"object","faces"}, "invalid selection for "+role)
                name,indices=entry["object"],entry["faces"]
                require(isinstance(indices,list) and indices and all(type(i) is int for i in indices),
                        "select evaluated polygon IDs for "+role)
            pts,polys=extract(name)
            if indices is None:
                require(name!=config["head"], "the whole head cannot count as an interior part")
                indices=list(range(len(polys)))
            require(indices and min(indices)>=0 and max(indices)<len(polys), "missing or invalid faces for "+role)
            keys={(name,i) for i in indices}
            require(len(keys)==len(indices) and used.isdisjoint(keys),"faces reused for "+role)
            used.update(keys)
            fs=[polys[i] for i in sorted(indices)]
            ids=sorted({i for face in fs for i in face})
            v=pts[ids]
            require(len(ids)>=4 and np.isfinite(v).all() and
                    np.linalg.matrix_rank(v-v.mean(axis=0),tol=unit*1e-7)==3,
                    "empty, flat or degenerate geometry in "+role)
            require(np.all(v>=box_min-unit*.01) and np.all(v<=box_max+unit*.01),
                    role+" lies outside the neutral head bounds")
            signature=digest(sorted(map(tuple,v.tolist())))
            require(signature not in signatures, "duplicated geometry in "+role)
            signatures.add(signature)
            topology.append([name,fs])
            samples.append(v)
        v=np.concatenate(samples)
        result[role]=dict(topology=digest(topology), shape=digest([topology,v.tolist()]),
                          objects=[x[0] for x in topology], polygons=sum(len(x[1]) for x in topology),
                          bounds=[v.min(axis=0).tolist(),v.max(axis=0).tolist()])
    return result
