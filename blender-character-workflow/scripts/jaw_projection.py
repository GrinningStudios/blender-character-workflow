"""2D checks for a projected 3D jaw. x right, y down. No camera or mesh edits."""
from math import isfinite

def sample(path, x):
    """Segments must be marked visible. None splits a path at an occlusion."""
    ys = []
    for a, b in zip(path, path[1:]):
        if a is None or b is None or not min(a[0], b[0]) <= x <= max(a[0], b[0]):
            continue
        if a[0] == b[0]:
            return None
        ys.append(a[1] + (x-a[0]) * (b[1]-a[1]) / (b[0]-a[0]))
    return ys[0] if ys and max(ys)-min(ys) < 1.e-6 else None

def inspect_jaw(chin, bend, border, throat, height):
    """Pass visible screen polylines, splitting at hidden sections with None.
    Height is the common crown-to-chin reference length in pixels.
    Use only profile for anatomical run and rise. All others are projections.
    A negative gap means the marked throat lies above the marked edge.
    """
    if not isfinite(height) or height <= 0:
        raise ValueError('Use a positive head height')
    for point in [chin, bend, *border, *throat]:
        if point is not None and (len(point)!=2 or not all(map(isfinite,point))):
            raise ValueError('Use finite projected pairs')
    dx = bend[0]-chin[0]
    if abs(dx) < 1.e-6:
        raise ValueError('Use a visible nonvertical chin-to-corner span')
    gaps = []
    for t in (0.25, 0.50, 0.75):
        x = chin[0] + t * dx
        a, b = sample(border,x), sample(throat,x)
        gaps.append(None if None in (a,b) else (b-a)/height)
    return dict(run=abs(dx)/height,rise=(chin[1]-bend[1])/height,gaps=gaps)

if __name__ == '__main__':
    a,b=(0,80),(100,40)
    t=[(0,90),(100,50)]
    r=inspect_jaw(a,b,[a,b],t,100)
    assert r==dict(run=1,rise=.4,gaps=[.1,.1,.1])
    assert inspect_jaw(b,a,[b,a],t[::-1],100)['gaps']==r['gaps']
    assert inspect_jaw(a,b,[a,b],[t[0],None,t[1]],100)['gaps']==[None]*3
    assert sample([a,b,(0,0)],50) is None
    assert sample([a,(50,60),b],50)==60
    print('Jaw measurement tests passed')

