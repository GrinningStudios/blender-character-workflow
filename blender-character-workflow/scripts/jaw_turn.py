"""Audit one ordered profile trace through the rear jaw. No mesh edits.
Use equally registered, orthographic profile points in (back, up) coordinates.
Supply arc distances in the units of the trace. A missing return is unverified.
"""
from math import atan2, degrees, dist, isfinite

def turn_check(points, start, end, span):
    """Compare straight approach, curved region and ascent at equal window lengths.
    start/end are arc distances marking a proposed bend. Positive turn = up.
    """
    p = [tuple(x) for x in points]
    if len(p)<3 or any(len(x)!=2 or not all(map(isfinite,x)) for x in p):
        raise ValueError('Choose at least three finite points from one continuous trace')
    if not all(map(isfinite,(start,end,span))) or span<=0 or start<0 or end<=start:
        raise ValueError('Invalid arc distances')
    d = [0.]
    for a,b in zip(p,p[1:]):
        length=dist(a,b)
        if length<=0: raise ValueError('Coincident samples')
        d.append(d[-1]+length)
    if start<span or end+span>d[-1]+1.e-9:
        return dict(status='missing approach or return',length=d[-1])
    def at(s):
        for i,r in enumerate(d[1:]):
            if s<=r+1.e-9:
                t=(s-d[i])/(r-d[i])
                return tuple(a+t*(b-a) for a,b in zip(p[i],p[i+1]))
        raise ValueError('Arc too short')
    def heading(s,t):
        a,b=at(s),at(t)
        if dist(a,b)<1.e-10: raise ValueError('Collapsed chord')
        return degrees(atan2(b[1]-a[1],b[0]-a[0]))
    incoming=heading(start-span,start)
    bend=heading(start,end)
    outgoing=heading(end,end+span)
    return dict(status='measured',approach=incoming,bend=bend,ascent=outgoing,
                turn=(outgoing-incoming+180)%360-180,length=d[-1])

if __name__=='__main__':
    for trace in [[(0,0),(3,0),(4,1),(4,4)],[(0,0),(1,0),(3,0),(4,1),(4,2),(4,4)]]:
        q=turn_check(trace,3,3+2**.5,2)
        assert abs(q['turn']-90)<1.e-7 and abs(q['bend']-45)<1.e-7
        assert turn_check(trace[:3],2,3,2)['status'].startswith('missing')
    assert abs(turn_check([(0,0),(2,1),(7,3.5)],2,4,1)['turn']) < 1.e-6
    assert turn_check([(0,0),(3,0),(4,-1),(4,-4)],3,3+2**.5,1)['turn']==-90
    print('Jaw turn checks passed')

