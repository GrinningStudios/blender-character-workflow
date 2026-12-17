"""Read-only symmetry and connectivity checks. Python 3.10+, no dependencies."""
from collections import Counter, defaultdict
from itertools import product
from math import dist, floor, isfinite, sqrt


def canonical(seq):
    # Winding matters. Ignore where the face cycle starts.
    i = seq.index(min(seq))
    return seq[i:] + seq[:i]


def audit(points, faces, *, tol, region=None, allowed_boundary=(), rings=None,
          max_side_ratio=6.0, edges=None):
    """Full neutral cage in mirror coordinates (local X=0). Region uses global IDs.
    Pass approved real open edges as pairs. A region cut is not an opening.
    Counts use directed discrepancies, not pairs. Quality flags require human review.
    """
    if not isfinite(tol) or tol <= 0:
        raise ValueError("Choose a finite positive positional tolerance")
    V = set(range(len(points))) if region is None else set(region)
    if not V or min(V)<0 or max(V)>=len(points):
        raise ValueError("Empty or invalid region")
    if any(len(points[i])!=3 or not all(map(isfinite, points[i])) for i in V):
        raise ValueError("Invalid coordinates")
    def edge(a,b):
        return (min(a,b), max(a,b))
    def grid(p):
        return tuple(floor(x/tol) for x in p)
    cells = defaultdict(list)
    for i in V:
        cells[grid(points[i])].append(i)
    offsets = list(product((-1,0,1),repeat=3))
    def nearby(p):
        x,y,z = grid(p)
        return [j for a,b,c in offsets for j in cells.get((x+a,y+b,z+c),())
                if dist(points[j], p)<=tol]
    counts = Counter()
    sample = defaultdict(list)
    def flag(name, item):
        counts[name]+=1
        if len(sample[name])<4:
            sample[name].append(item)
    pairs = {}
    residual = 0.
    center = 0
    sides = Counter()
    for i in sorted(V):
        x,y,z = points[i]
        if abs(x)<=tol:
            center += 1
            hits = nearby((0.,y,z))
            if hits != [i]:
                flag('split_or_ambiguous_seam',i)
                continue
            pairs[i] = i
            residual = max(residual,abs(x))
        else:
            sides[x>0]+=1
            hits = nearby((-x,y,z))
            if len(hits)!=1:
                flag('missing_peer' if not hits else 'ambiguous_peer',i)
                continue
            pairs[i]=hits[0]
            residual=max(residual,dist(points[hits[0]],(-x,y,z)))
    if not sides[True] or not sides[False]:
        flag('need_both_halves',len(V))
    for i,j in pairs.items():
        if pairs.get(j)!=i:
            flag('nonreciprocal',i)
    use = defaultdict(list)
    fans = defaultdict(list)
    cycles = set()
    all_faces = set()
    shapes = Counter()
    problems = Counter()
    crossing = 0
    elongated = []
    cut_ids = []
    for fidx,face in enumerate(faces):
        f=tuple(face)
        if V.isdisjoint(f):
            continue
        if len(f)<3 or len(set(f))!=len(f) or min(f)<0 or max(f)>=len(points):
            flag('invalid_face',fidx)
            continue
        tag=tuple(sorted(f))
        if tag in all_faces:
            flag('duplicate_face',fidx)
        all_faces.add(tag)
        lens=[]
        for j,a in enumerate(f):
            b=f[(j+1)%len(f)]
            if a in V:
                fans[a].append((f[j-1],b))
            if a in V or b in V:
                use[edge(a,b)].append(a<b)
                lens.append(dist(points[a],points[b]))
        if not V.issuperset(f):
            crossing+=1
            cut_ids.append(fidx)
            continue
        shapes[len(f)]+=1
        cycles.add(canonical(f))
        if len(f)>4:
            flag('ngon',fidx)
        if min(lens)<=tol:
            flag('collapsed_edge',fidx)
        elif max(lens)>min(lens)*max_side_ratio:
            problems['long_side_ratio']+=1
            elongated.append((fidx,round(max(lens)/min(lens),3)))
        # Area vector catches collinearity and cancelling bow ties.
        nx=ny=nz=0.
        for a,b in zip(f, f[1:]+f[:1]):
            x,y,z=points[a]
            u,v,w=points[b]
            nx+=y*w-z*v
            ny+=z*u-x*w
            nz+=x*v-y*u
        if sqrt(nx*nx+ny*ny+nz*nz)<=tol*tol:
            flag('zero_area',fidx)
    if not cycles:
        flag('no_in_scope_faces',len(V))
    if edges is not None:
        for a,b in edges:
            if (a in V or b in V) and edge(a,b) not in use:
                flag('wire_edge',(a,b))
    allowed={edge(a,b) for a,b in allowed_boundary}
    actual={e for e,ds in use.items() if len(ds)==1}
    for e in actual-allowed:
        flag('open_edge',e)
    for e in allowed-actual:
        flag('stale_boundary_exception',e)
    for e,ds in use.items():
        if len(ds)>2:
            flag('nonmanifold_edge',e)
        elif len(ds)==2 and ds[0]==ds[1]:
            flag('winding',e)
        a,b=e
        if a in V and b in V:
            if a not in pairs or b not in pairs or edge(pairs[a],pairs[b]) not in use:
                flag('unmatched_edge',e)
    for f in cycles:
        if not all(i in pairs for i in f) or canonical(tuple(pairs[i] for i in reversed(f))) not in cycles:
            flag('unmatched_face',f)
    valence=Counter()
    for i in V:
        if not fans[i]:
            flag('loose_vertex',i)
            continue
        links=defaultdict(set)
        for a,b in fans[i]:
            links[a].add(b)
            links[b].add(a)
        valence[len(links)]+=1
        seen=set()
        todo=[next(iter(links))]
        while todo:
            a=todo.pop()
            if a not in seen:
                seen.add(a)
                todo.extend(links[a]-seen)
        if len(seen)!=len(links):
            flag('disconnected_fan',i)
    # Relative winding alone cannot detect a completely inverted closed shell.
    # Signed volume is meaningful only on consistently closed, oriented surfaces.
    volume_checks = []
    if not crossing and not actual and cycles and not counts:
        by_vertex=defaultdict(list)
        for f in cycles:
            for v in f:
                by_vertex[v].append(f)
        remaining=set(cycles)
        while remaining:
            start=remaining.pop()
            todo=[start]
            origin=points[start[0]]
            vol6=0.
            while todo:
                f=todo.pop()
                for v in f:
                    for neighbor in by_vertex[v]:
                        if neighbor in remaining:
                            remaining.remove(neighbor)
                            todo.append(neighbor)
                a,b,c=(k-o for k,o in zip(points[f[0]],origin))
                for j in range(1,len(f)-1):
                    d,e,h=(k-o for k,o in zip(points[f[j]],origin))
                    u,v,w=(k-o for k,o in zip(points[f[j+1]],origin))
                    vol6+=a*(e*w-h*v)+b*(h*u-d*w)+c*(d*v-e*u)
            volume_checks.append(vol6/6)
            if vol6<=0:
                flag('inward_or_zero_volume_shell',start)
    else:
        problems['manual_orientation_check']=1
    for name,ids in (rings or {}).items():
        ids=set(ids)
        if len(ids)<3 or not ids<=V:
            flag('invalid_ring',name)
            continue
        graph={i:set() for i in ids}
        for a,b in use:
            if a in ids and b in ids:
                graph[a].add(b)
                graph[b].add(a)
        seen=set()
        todo=[min(ids)]
        while todo:
            i=todo.pop()
            if i not in seen:
                seen.add(i)
                todo.extend(graph[i]-seen)
        if seen!=ids or any(len(v)!=2 for v in graph.values()):
            flag('broken_ring',name)
    return dict(structural_pass=not counts, vertices=len(V), center=center,
                paired_vertices=len(pairs)-center, max_matched_error=residual,
                tolerance=tol, face_sizes=dict(shapes), cut_faces=crossing,
                valence=dict(valence), errors=dict(counts), examples=dict(sample),
                review=dict(problems), rings_checked=list(rings or {}),
                cut_face_ids=cut_ids, signed_volumes=volume_checks,
                elongated_faces=sorted(elongated,key=lambda row:-row[1]))


def check_object(obj, *, tol, group=None, ring_groups=(), **kwargs):
    """Blender Object Mode. Only reads the stored cage, never the active pose."""
    if obj.type!='MESH' or obj.mode!='OBJECT':
        raise ValueError("Select the full cage in Object Mode")
    m=obj.data
    def members(name):
        k=obj.vertex_groups[name].index
        return {v.index for v in m.vertices if any(g.group==k and g.weight>0 for g in v.groups)}
    result=audit([tuple(v.co) for v in m.vertices],(tuple(f.vertices) for f in m.polygons),
                 edges=(tuple(e.vertices) for e in m.edges),tol=tol,
                 region=members(group) if group else None,
                 rings={name:members(name) for name in ring_groups},**kwargs)
    result.update(object=obj.name, data=m.name, local_x_edit_mirror=bool(m.use_mirror_x),
                  active_mirror_modifiers=[a.name for a in obj.modifiers
                                           if a.type=='MIRROR' and a.show_viewport])
    return result


def selftest():
    p=[(-1,0,0),(0,0,0),(1,0,0),(-1,1,0),(0,1,0),(1,1,0)]
    fs=[(0,1,4,3),(1,2,5,4)]
    rim=[(0,1),(1,2),(2,5),(5,4),(4,3),(3,0)]
    def test(f=fs,q=p,**kw):
        return audit(q,f,tol=1e-7,allowed_boundary=rim,**kw)
    assert test(rings={'outer_left':fs[0]})['structural_pass']
    assert test([(0,1,4),(0,4,3),(2,4,1),(2,5,4)])['structural_pass']
    assert 'unmatched_edge' in test([(0,1,4),(0,4,3),(1,2,5),(1,5,4)])['errors']
    assert 'missing_peer' in test(q=[(-1.1,0,0)]+p[1:])['errors']
    assert 'split_or_ambiguous_seam' in test(q=p+[p[1]])['errors']
    assert 'winding' in test([fs[0],fs[1][::-1]])['errors']
    assert 'broken_ring' in test(rings={'broken':[0,1,4]})['errors']
    assert 'duplicate_face' in test(fs+[fs[0]])['errors']
    assert 'wire_edge' in test(edges=[(0,5)])['errors']
    assert 'open_edge' in audit(p,fs,tol=1e-7)['errors']
    assert 'need_both_halves' in test(region=[0,1,3,4])['errors']
    box=[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
    sides=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    assert audit(box,sides,tol=1e-7)['signed_volumes']==[4.]
    assert 'inward_or_zero_volume_shell' in audit(box,[f[::-1] for f in sides],tol=1e-7)['errors']
    assert len(test(q=[(x,y*10,z) for x,y,z in p])['elongated_faces'])==2
    assert test()['review']['manual_orientation_check']
    print('15 topology checks passed')


if __name__=='__main__':
    selftest()
