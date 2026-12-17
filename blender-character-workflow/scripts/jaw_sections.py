"""Measure a jaw on an evaluated Blender BVH, in local coordinate units.
Head forward is -Y, up is +Z. Use uniform scale and the same registration.
"""
from math import atan2, degrees, sin, cos, radians, hypot

def clearance(tree, depth, jaw_z, neck_z, reach):
    """Positive distance means the near jaw extends laterally past the neck."""
    def x(z):
        pt=tree.ray_cast((reach,depth,z),(-1,0,0))[0]
        return pt.x if pt is not None else None
    a,b=x(jaw_z),x(neck_z)
    if a is None or b is None:
        return None
    return a,b,a-b

def roll(tree, x, pitch, upper, lower, reach, samples=480, thresholds=(25,45,65), radius=0):
    """Trace down a low view at fixed lateral x. Return projected locations
    at three slopes of the visible surface. Missing/ambiguous = inspect by hand.
    """
    a=radians(pitch)
    c,s=cos(a),sin(a)
    out=[]
    for i in range(samples+1):
        h=upper+(lower-upper)*i/samples
        p,n,_,_=tree.ray_cast((x,-reach*c+h*s,-reach*s-h*c),(0,c,s))
        if p is None:continue
        out.append((h,degrees(atan2(-n.z,hypot(n.x,n.y))),p.y,p.z))
    step=(lower-upper)/samples
    if radius:
        k=round(radius/step)
        def average(i):
            if i<k or i+k>=len(out):return out[i]
            if out[i+k][0]-out[i-k][0]>(2*k+.5)*step:return out[i]
            return (out[i][0],sum(o[1] for o in out[i-k:i+k+1])/(2*k+1))
        out=[average(i) for i in range(len(out))]
    result=[]
    for t in thresholds:
        hits=[b for a,b in zip(out,out[1:]) if a[1]<t<=b[1] and b[0]-a[0]<1.5*(lower-upper)/samples]
        if len(hits)!=1:return None
        result.append(hits[0][0])
    return tuple(result) if result[-1]>result[0] else None

def bend(points):
    """Signed turning angles for ordered (lateral, projected down) points."""
    if len(points)<3 or any(b[0]<=a[0] for a,b in zip(points,points[1:])):
        raise ValueError("Use at least three distinct ordered lateral positions")
    headings=[degrees(atan2(b[1]-a[1],b[0]-a[0])) for a,b in zip(points,points[1:])]
    return [b-a for a,b in zip(headings,headings[1:])]

if __name__=='__main__':
    assert bend([(-1,1),(0,0),(1,1)])==[90.0]
    assert bend([(-1,0),(0,0),(1,0)])==[0.0]
    assert bend([(-1,.2),(0,0),(1,.2)])[0]<45
    print("Projected bend tests passed")

