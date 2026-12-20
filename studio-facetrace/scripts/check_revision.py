"""Compare two saved mesh revisions in a disposable Blender process. Never saves."""
import argparse
import json
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

parser = argparse.ArgumentParser()
for arg in ("before", "old_object", "after", "new_object"):
    parser.add_argument(arg)
parser.add_argument("--expression", action="append", default=[])
parser.add_argument("--blink", nargs="+", default=[])
parser.add_argument("--corrective")
args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def xyz(points):
    out = np.empty(len(points)*3, dtype=np.float32)
    points.foreach_get("co", out)
    require(np.isfinite(out).all(), "Nonfinite coordinates")
    return out.reshape(-1,3)

def evaluated(obj):
    bpy.context.view_layer.update()
    return obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data

def faces(mesh):
    return [tuple(p.vertices) for p in mesh.polygons]

def read(path, name):
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False)
    obj = bpy.data.objects[name]
    raw = obj.data
    ev = evaluated(obj)
    blocks = raw.shape_keys.key_blocks if raw.shape_keys else []
    require(all(abs(k.value)<1e-6 for k in list(blocks)[1:]), "File opens posed")
    return (obj, faces(raw), faces(ev), xyz(raw.vertices), xyz(ev.vertices),
            {k.name:xyz(k.data) for k in blocks}, np.array(obj.matrix_world))

def contacts(mesh, polygons):
    require(faces(mesh)==polygons, "Evaluated topology changed during pose")
    tree = BVHTree.FromPolygons(xyz(mesh.vertices).tolist(), polygons)
    return {(i,j) for i,j in tree.overlap(tree)
            if i<j and set(polygons[i]).isdisjoint(polygons[j])}

def pose(obj, expr, amount, blink):
    blocks = obj.data.shape_keys.key_blocks
    for name in args.expression:
        blocks[name].value = amount if name==expr else 0
    for i,name in enumerate(args.blink,1):
        blocks[name].value = max(0,1-abs(i-blink*len(args.blink)))
    return evaluated(obj)

old, f, ef, v, ev, originals, matrix = read(args.before,args.old_object)
steps = range(9) if args.blink else range(1)
baseline = {}
if args.expression:
    for j in steps:
        for i,name in enumerate(args.blink,1):
            old.data.shape_keys.key_blocks[name].value = max(0,1-abs(i-j*len(args.blink)/8))
        baseline[j] = contacts(evaluated(old),ef)

obj, g, eg, w, ew, current, world = read(args.after,args.new_object)
require(f==g and ef==eg,"Topology differs")
require(np.array_equal(matrix,world),"Object transform differs")
require(np.array_equal(v,w) and np.array_equal(ev,ew),"Neutral coordinates differ")
for name, points in originals.items():
    require(name in current and np.array_equal(points,current[name]), "Changed key "+name)
print("NEUTRAL_OK",len(w),"vertices",len(g),"faces",len(originals),"preserved keys")
if baseline:
    print("BASELINE_CONTACTS",json.dumps({j:sorted(p) for j,p in baseline.items() if p}))
for expr in args.expression:
    values = []
    for a,t in [(i/10,0) for i in range(11)]+[(1,j/8) for j in steps if j]:
        mesh = pose(obj,expr,a,t)
        if a==1 and t==0:
            require(not np.array_equal(xyz(mesh.vertices),ew), expr+" produced no motion")
        added = contacts(mesh,eg)-baseline[round(t*8)]
        require(not added, f"{expr} {a} blink {t} new intersections {sorted(added)[:8]}")
        if args.corrective and a==1:
            values.append(round(obj.data.shape_keys.key_blocks[args.corrective].value,5))
    require(np.array_equal(xyz(pose(obj,expr,0,0).vertices),ew),"Failed neutral return")
    print("POSE_OK",expr,"corrective samples",values)
print("AUDIT_OK")

