"""Geometry diagnostics for the existing evaluated lid pairs and eye rig.
Head space: X lateral, -Y forward, Z up. No Blender import or automatic score.
"""
from math import atan2, degrees, dist, hypot, isfinite


def point(p):
    p = tuple(map(float, p))
    if len(p) != 3 or not all(map(isfinite,p)):
        raise ValueError("Expected a finite XYZ point")
    return p


def diff(p,q):
    return tuple(x-y for x,y in zip(p,q))


def dot(p,q):
    return sum(x*y for x,y in zip(p,q))


def nearest(p,a,b):
    d = diff(b,a)
    d2 = dot(d,d)
    t = min(1,max(0,dot(diff(p,a),d)/d2)) if d2 else 0
    return dist(p,[x+t*y for x,y in zip(a,d)]),t


def profile(vertices, pairs, ends=None):
    """Inner-to-outer aperture in the head-front plane, independent of lashes.
    ends can be the actual inner and outer shared corner IDs. Without them
    the chord joins the midpoints of the first and last sampled pairs.
    """
    if len(pairs)<3:
        raise ValueError("Use both ends and intermediate paired margins")
    ids=[i for a,b in pairs for i in (a,b)]
    if ends is not None:
        if len(ends)!=2:
            raise ValueError("Expected inner and outer corners")
        ids+=list(ends)
    if any(type(i) is not int or not 0<=i<len(vertices) for i in ids) or len(set(ids))!=len(ids):
        raise ValueError("Supply unique paired IDs excluding shared corners")
    v={i:point(vertices[i]) for i in ids}
    def mid(pair):
        return tuple((a+b)/2 for a,b in zip(v[pair[0]],v[pair[1]]))
    a,b=(v[ends[0]],v[ends[1]]) if ends is not None else (mid(pairs[0]),mid(pairs[-1]))
    dx,dy,dz=diff(b,a)
    width=hypot(dx,dz)
    if not dx:
        raise ValueError("Collapsed frontal span or invalid contact order")
    def station(p):
        x,_,z=diff(p,a)
        return [(x*dx+z*dz)/width**2, (z*abs(dx)-x*dz*(1 if dx>0 else -1))/width**2]
    hi,lo=([station(v[p[j]]) for p in pairs] for j in (0,1))
    return dict(chord="corners" if ends is not None else "sample_midpoints",
                span=width, tilt_deg=degrees(atan2(dz,abs(dx))), outer_setback=dy,
                upper_peak=max(hi,key=lambda p:p[1]), lower_low=min(lo,key=lambda p:p[1]),
                max_vertical_gap=max(v[i][2]-v[j][2] for i,j in pairs),
                max_pair_distance=max(dist(v[i],v[j]) for i,j in pairs))


def blink(states, pairs, adjacency):
    """Use open, half and full arrays after the workflow closure check."""
    if len(states)!=3 or len({len(v) for v in states})!=1:
        raise ValueError("Supply the same evaluated topology in all three poses")
    neighbors={}
    for a,b in adjacency:
        neighbors.setdefault(a,set()).add(b)
        neighbors.setdefault(b,set()).add(a)
    result={}
    for side,rows in pairs.items():
        ends=[]
        used={i for pair in rows for i in pair}
        for a,b in (rows[0],rows[-1]):
            common=(neighbors.get(a,set()) & neighbors.get(b,set()))-used
            if len(common)==1:
                ends.append(next(iter(common)))
        if len(set(ends))!=2:
            ends=None
        if sum(abs(states[0][i][0]) for i in rows[0])>sum(abs(states[0][i][0]) for i in rows[-1]):
            rows=rows[::-1]
            if ends: ends.reverse()
        r=[profile(v,rows,ends) for v in states]
        start,half,closed=states
        travel=[dist(start[i],closed[i]) for i in used]
        excursion=max(nearest(half[i],start[i],closed[i])[0] for i in used)
        result[side]=dict(corner_candidates=ends, neutral=r[0], half=r[1], full=r[2],
                          half_span_ratio=r[1]["span"]/r[0]["span"],
                          max_half_off_segment=excursion, max_travel=max(travel))
    return result


def sphere_clearance(path,center,radius):
    """Signed minimum separation along consecutive 3D edges, in model units."""
    path=[point(p) for p in path]
    center=point(center)
    if len(path)<2 or not isfinite(radius) or radius<=0:
        raise ValueError("Expected an ordered polyline and positive radius")
    (d,t),i=min((nearest(center,a,b),i) for i,(a,b) in enumerate(zip(path,path[1:])))
    return dict(min_clearance=d-radius, segment=i, fraction=t,
                max_vertex_clearance=max(dist(x,center)-radius for x in path))


def aim_error(pivot,axis_point,target):
    """Angle in degrees between the calibrated aim axis and a finite target."""
    pivot=point(pivot)
    a,b=diff(point(axis_point),pivot),diff(point(target),pivot)
    if not hypot(*a) or not hypot(*b):
        raise ValueError("Aim axis and target must extend from the pivot")
    cross=[a[i-1]*b[i]-a[i]*b[i-1] for i in range(3)]
    return degrees(atan2(hypot(*cross),dot(a,b)))


def selftest():
    v=[(0,0,0),(4,1,0),(1,0,2),(1,0,-1),(2,0,1.5),(2,0,-1),
       (3,0,1),(3,0,-2)]
    pairs=[(2,3),(4,5),(6,7)]
    r=profile(v,pairs,[0,1])
    assert r["upper_peak"]==[.25,.5] and r["lower_low"]==[.75,-.5]
    assert profile([(-x,y,z) for x,y,z in v],pairs,[0,1])==r
    shut=[(x,y,0) for x,y,z in v]
    h=[(x,y,z/2) for x,y,z in v]
    links={(0,2),(0,3),(1,6),(1,7)}
    def test():
        return blink([v,h,shut],{"L":pairs},links)["L"]
    assert test()["max_half_off_segment"]==0 and test()["half_span_ratio"]==1
    h[4]=(2,-.4,.75)
    assert test()["max_half_off_segment"]==.4
    h[1]=(3,1,0)
    assert test()["half_span_ratio"]==.75
    assert blink([v,h,shut],{"L":pairs},set())["L"]["corner_candidates"] is None
    c=(0,0,0)
    q=sphere_clearance([(-.6,.8,0),(.6,.8,0)],c,1)
    assert abs(q["min_clearance"]+.2)<1e-10 and q["fraction"]==.5
    assert sphere_clearance([(-1,1,0),(1,1,0)],c,1)["min_clearance"]==0
    for x in (-1,1):
        assert aim_error((x,0,0),(.5*x,-5,0),(0,-10,0))<1e-9
        assert aim_error((x,0,0),(x,-1,0),(0,-10,0))>5
    assert aim_error(c,(0,1,0),(0,-1,0))==180
    for fn,args in [(aim_error,(c,c,v[1])),(sphere_clearance,([c,c],c,0)),
                    (profile,(v,pairs,[0,2])),(profile,(v,pairs,[0,-1]))]:
        try:
            fn(*args)
        except ValueError:
            continue
        raise AssertionError(args)
    print("Aperture, blink, clearance and aim checks passed")


if __name__=="__main__":
    selftest()
