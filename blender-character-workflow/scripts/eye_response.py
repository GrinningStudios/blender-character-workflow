"""Head-local measured eye response. Run with a sampler on the reopened deliverable.
The sampler exercises real public controls, updates evaluation and reads mesh points.
No Blender dependency. Does not certify visibility, contact or artistic quality.
"""
from math import dist, isfinite

def check(sample, minimum=.08, tolerance=.01):
    """sample(pose) returns L and R dicts with pupil, iris and paired upper/lower.
    Coordinates are (horizontal, depth, up), positive horizontal to screen right
    in frontal view. L is the character's left on screen right. Use stable samples
    along the contact rails, including near both corners. Thresholds are fractions
    of maximum neutral lid separation. Change them for scale or deliberate bias.
    """
    if not 0 < tolerance < minimum < 1:
        raise ValueError("Choose 0 < tolerance < minimum < 1")
    errors, report, base = [], {}, {}
    def require(cond, reason):
        if not cond:
            errors.append(reason)
    def point(v):
        p = tuple(map(float,v))
        if len(p)!=3 or not all(map(isfinite,p)):
            raise ValueError("Expected finite XYZ")
        return p
    for tag in ("neutral","left","right","up","down","near","wink.L","wink.R",
                "half","blink","blink.up","blink.down","reset"):
        data = sample(tag)
        report[tag] = {}
        for side in "LR":
            d = data[side]
            p, i = point(d["pupil"]), point(d["iris"])
            u, l = [tuple(map(point,d[k])) for k in ("upper","lower")]
            if len(u)!=len(l) or len(u)<7:
                raise ValueError("Pair at least seven corresponding lid samples")
            gap = max(map(dist,u,l))
            if tag=="neutral":
                if gap<=0:
                    raise ValueError("No neutral aperture")
                base[side] = p,i,u,l,gap
            q,j,a,b,h = base[side]
            if len(a)!=len(u):
                raise ValueError("Landmark count changed")
            dx,dy,dz = [(x-y)/h for x,y in zip(p,q)]
            slip = dist((dx,dy,dz),[(x-y)/h for x,y in zip(i,j)])
            drift = max(map(dist,u+l,a+b))/h
            report[tag][side] = dict(dx=dx,dz=dz,gap=gap/h,slip=slip,lid_change=drift)
            msg = tag+" "+side+" "
            require(slip<=minimum,msg+"pupil/iris displacement differs")
            sign = -1 if side=="L" else 1
            motion = {"left":-dx,"right":dx,"up":dz,"down":-dz,"near":sign*dx}
            if tag in motion:
                require(motion[tag]>=minimum,msg+"insufficient or reversed gaze")
            if tag in ("up","down"):
                follow = sum(x[2]-y[2] for x,y in zip(u,a))/(len(a)*h)
                require(follow*(1 if tag=="up" else -1)>tolerance,msg+"upper lid follow absent/reversed")
            if tag.startswith("blink") or tag=="wink."+side:
                require(gap/h<=tolerance,msg+"open seam")
            if tag=="half":
                require(.15<gap/h<.85,msg+"bad intermediate blink")
            if tag=="reset" or (tag.startswith("wink") and tag!="wink."+side):
                require(max(drift,dist(p,q)/h,dist(i,j)/h)<=tolerance,msg+"residual or cross-talk")
    return dict(errors=errors, measurements=report)

