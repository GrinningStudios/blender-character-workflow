"""Inspect a single nostril on a raw quad cage. No Blender or file writes."""
from collections import Counter
from math import dist, hypot, isfinite
from statistics import median


def xyz(p):
    if len(p) != 3 or not all(isfinite(x) for x in p):
        raise ValueError("Expected finite XYZ coordinates")
    return tuple(map(float, p))


def measure(vertices, faces, rows, inward):
    """rows = [outer support, rim, first inside, ...] in matching cyclic order.
    inward points into this nasal passage in the same coordinate system.
    Positive step means recession along that direction. No artistic score.
    """
    rows = [list(row) for row in rows]
    if len(rows) < 3 or len(rows[0]) < 3 or len({len(r) for r in rows}) != 1:
        raise ValueError("Supply equal-length support, rim and inner rings")
    ids = [i for row in rows for i in row]
    if len(set(ids)) != len(ids) or any(type(i) is not int or not 0 <= i < len(vertices) for i in ids):
        raise ValueError("Expected distinct zero-based vertex IDs without repeated endpoints")
    v = {i: xyz(vertices[i]) for i in ids}
    axis = xyz(inward)
    length = hypot(*axis)
    if not length or not isfinite(length):
        raise ValueError("Supply a nonzero inward axis")
    axis = [x / length for x in axis]
    quads, edges = Counter(), Counter()
    for face in faces:
        f = tuple(face)
        for i, a in enumerate(f):
            b = f[i-1]
            if a in v and b in v:
                edges[b, a] += 1
        if len(f) == 4 and all(a in v for a in f):
            j = f.index(min(f))
            quads[f[j:] + f[:j]] += 1
    n = len(rows[0])
    for outer, inner in zip(rows, rows[1:]):
        for i in range(n):
            f = (outer[i-1], outer[i], inner[i], inner[i-1])
            j = f.index(min(f))
            f = f[j:] + f[:j]
            if quads[f] + quads[f[:1] + f[1:][::-1]] != 1:
                raise ValueError(f"Missing or duplicated quad across {f}. Check ring order")
            for j, a in enumerate(f):
                b = f[j-1]
                if edges[a, b] != 1 or edges[b, a] != 1:
                    raise ValueError(f"Open, nonmanifold or reversed edge {a}, {b}. Include surrounding faces")
                if v[a] == v[b]:
                    raise ValueError(f"Collapsed edge {a}, {b}")
    rim = rows[1]
    span = max(dist(v[a], v[b]) for a in rim for b in rim)
    def step(a, b):
        return sum((y-x)*d for x,y,d in zip(v[a],v[b],axis))
    result = []
    for a,b in zip(rows[1:], rows[2:]):
        steps = [step(i,j) for i,j in zip(a,b)]
        depth = [step(i,j) for i,j in zip(rim,b)]
        result.append(dict(step=steps, inspect_edges=[(i,j) for i,j,s in zip(a,b,steps) if s<=0],
                           depth_from_rim=depth, median_depth_over_span=median(depth)/span))
    return dict(rim_span=span, inward=axis, strips=result)


def selftest():
    xy = [(1,0),(0,1),(-1,0),(0,-1)]
    v = [(x*r,y*r,z) for r,z in [(2,0),(1,0),(.8,1)] for x,y in xy]
    rows = [list(range(i,i+4)) for i in (0,4,8)]
    f = [[3,2,1,0],[8,9,10,11]]
    for a,b in zip(rows,rows[1:]):
        f += [[a[i-1],a[i],b[i],b[i-1]] for i in range(4)]
    def check(points=v, faces=f, rings=rows, axis=(0,0,2)):
        return measure(points,faces,rings,axis)["strips"][0]
    assert check()["median_depth_over_span"] == .5
    assert check([(y*4,z*4,-x*4) for x,y,z in v],axis=(0,1,0)) == dict(
        step=[4.]*4, inspect_edges=[], depth_from_rim=[4.]*4,median_depth_over_span=.5)
    assert check(v[:-1]+[(0,-.8,-1)])["inspect_edges"] == [(7,11)]
    assert len(check([(x,y,0) for x,y,z in v])["inspect_edges"]) == 4
    for kw in (dict(faces=f[:-1]), dict(faces=f+[f[-1]]), dict(axis=(0,0,0)),
               dict(rings=rows[:2]), dict(rings=rows[:2]+[rows[-1][::-1]]),
               dict(faces=f[:-1]+[f[-1][::-1]]), dict(points=v[:-1]+[v[7]])):
        try:
            check(**kw)
        except ValueError:
            continue
        raise AssertionError(kw)
    print("Nostril strip checks passed")


if __name__ == "__main__":
    selftest()
