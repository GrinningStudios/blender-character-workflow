"""Inspect paired lip samples in head space and rigid teeth in owner space.
No file IO, Blender dependency, global score or automatic approval.
"""
from math import dist, hypot, isfinite


def point(x):
    v = tuple(map(float, x))
    if len(v) != 3 or not all(map(isfinite, v)):
        raise ValueError("Expected a finite XYZ point")
    return v


def unit(x):
    v = point(x)
    size = hypot(*v)
    if not size or not isfinite(size):
        raise ValueError("Supply a nonzero direction")
    return tuple(t/size for t in v)


def offset(a, b, direction):
    return sum((x-y)*d for x,y,d in zip(a,b,direction))


def measure(vertices, upper, lower, up=(0,0,1), forward=(0,-1,0)):
    """Order both rows from the same corner to the other, with center at midpoint.
    Use one pair of rows per call, either visible margins or contact samples.
    Both endpoints may be shared. Interior samples must be distinct vertices.
    """
    up, forward = unit(up), unit(forward)
    if abs(sum(u*f for u,f in zip(up,forward))) > 1e-6:
        raise ValueError("Use perpendicular up and forward axes")
    upper, lower = list(upper), list(lower)
    n = len(upper)
    if n != len(lower) or n < 5 or n%2 == 0:
        raise ValueError("Use matching odd-length rows with a center and two corners")
    if any(type(i) is not int or not 0<=i<len(vertices) for i in upper+lower):
        raise ValueError("Invalid vertex ID")
    shared = {upper[i] for i in (0,-1) if upper[i]==lower[i]}
    if len(set(upper+lower)) != 2*n-len(shared):
        raise ValueError("Duplicated IDs or welded contact samples")
    a,b = ([point(vertices[i]) for i in row] for row in (upper,lower))
    mid = [tuple((x+y)/2 for x,y in zip(p,q)) for p,q in zip(a,b)]
    width = dist(mid[0],mid[-1])
    if not width:
        raise ValueError("Coincident mouth corners")
    gaps = [dist(p,q) for p,q in zip(a,b)]
    signed = [offset(p,q,up) for p,q in zip(a,b)]
    k = max(range(n), key=gaps.__getitem__)
    ends = []
    for i,j in ((0,1),(-1,-2)):
        ends.append(dict(ids=[upper[i],lower[i]],
                         last_rise=offset(mid[i],mid[j],up),
                         above_center=offset(mid[i],mid[n//2],up),
                         setback=offset(mid[n//2],mid[i],forward)))
    return dict(width=width, separation=gaps, vertical_gap=signed,
                upper_lead=[offset(p,q,forward) for p,q in zip(a,b)],
                reversed_pairs=[(upper[i],lower[i]) for i,s in enumerate(signed) if s<0],
                widest_pair=[upper[k],lower[k]], max_gap=gaps[k],
                max_gap_over_width=gaps[k]/width, corners=ends)


def arch_drift(rest_local, posed_local):
    """Corresponding evaluated tooth points in the intended owner's frame.
    Compare each arch separately. No best fit that would hide a slipped tooth.
    """
    if len(rest_local)!=len(posed_local) or len(rest_local)<3:
        raise ValueError("Supply at least three corresponding tooth samples")
    shifts = [dist(point(a),point(b)) for a,b in zip(rest_local,posed_local)]
    i = max(range(len(shifts)), key=shifts.__getitem__)
    return dict(max_shift=shifts[i], sample=i, shifts=shifts)


def selftest():
    # Sealed contact. Both corners are above center but only one turns up.
    v = [(-4,1,1),(-2,0,2),(0,-1,0),(2,0,.5),(4,1,1)]
    v += v[1:4]
    a,b = [0,1,2,3,4],[0,5,6,7,4]
    r = measure(v,a,b)
    assert r["max_gap"]==0 and [c["above_center"] for c in r["corners"]]==[1,1]
    assert [c["last_rise"] for c in r["corners"]]==[-1,.5]
    assert [c["setback"] for c in r["corners"]]==[2,2]
    w = v[:]
    w[6] = (0,-1,-2)
    w[7] = (2,0,1)
    m = measure(w,a,b)
    assert m["widest_pair"]==[2,6] and m["reversed_pairs"]==[(3,7)]
    assert m["max_gap_over_width"]==.25
    w[6] = (0,1,0)
    assert measure(w,a,b)["upper_lead"][2]==2
    assert measure([(z*2,x*2,y*2) for x,y,z in w],a,b,(1,0,0),(0,0,-1))["max_gap_over_width"]==.25
    assert arch_drift(v,v)["max_shift"]==0 and arch_drift(v,w)["sample"]==6
    assert arch_drift(v,[(x+1,y,z) for x,y,z in v])["max_shift"]==1
    for args in [(v,a,a),(v,a,b[:-1]),(v,a,b,(0,0,1),(0,0,1)),(v,a,b[::-1][:-1]+[-1]),
                 (v,a,[0,5,6,6,4]), (v,a,b,(0,0,0))]:
        try:
            measure(*args)
        except ValueError:
            continue
        raise AssertionError(args)
    print("Lip and arch checks passed")


if __name__ == "__main__":
    selftest()
