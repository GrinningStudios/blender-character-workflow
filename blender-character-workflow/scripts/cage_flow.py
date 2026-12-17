"""Plan quad patches and inspect facial strips on the raw mirrored cage. No Blender dependency."""
from collections import defaultdict


def patch(*counts):
    """Counts are boundary edges in cyclic order, including the closing side."""
    if len(counts) < 3 or any(type(c) is not int or c < 1 for c in counts):
        raise ValueError("Use positive integer span counts in boundary order")
    if sum(counts) % 2:
        raise ValueError(f"Odd perimeter {counts}. Replan a shared side and its neighbor")
    return "regular_grid" if len(counts) == 4 and counts[:2] == counts[2:] else "plan_redirect"


def strip(a, b, *, closed=False):
    """Join two registered rails. Choose the starting landmark and winding before calling."""
    a, b = list(a), list(b)
    if len(a) != len(b) or len(a) < (3 if closed else 2) or len(set(a+b)) != 2*len(a):
        raise ValueError("Use disjoint equal-length rails without repeated endpoints")
    return [(a[i-1], a[i % len(a)], b[i % len(a)], b[i-1])
            for i in range(1, len(a) + int(closed))]



def layout(patches):
    """Check named sides shared by adjacent quad patches. Sign follows traversal."""
    if not patches:
        raise ValueError("No patches")
    sides, result = {}, {}
    for name, boundary in patches.items():
        result[name] = patch(*(abs(n) for _, n in boundary))
        names = [side for side, _ in boundary]
        if len(set(names)) != len(names):
            raise ValueError(f"Repeated side in {name}")
        for side,n in boundary:
            if not side or type(n) is not int:
                raise ValueError(f"Expected a side name and signed integer in {name}")
            if side in sides:
                prior = sides[side]
                if prior is None or prior != -n:
                    raise ValueError(f"Check incidence, direction and count at {name}/{side}")
                sides[side] = None
            else:
                sides[side] = n
    return dict(routes=result, perimeter={s:n for s,n in sides.items() if n is not None})


def segments(ids):
    return zip(ids, ids[1:] + ids[:1])


def inspect(faces, paths):
    """Follow actual opposite edges from the feature margins toward the external cheek.
    Assumes a structurally audited quad surface with ordered primary paths.
    """
    faces = [tuple(f) for f in faces]
    adj, across = defaultdict(set), defaultdict(list)
    for k, f in enumerate(faces):
        if len(f) != 4 or len(set(f)) != 4:
            raise ValueError(f"Expected a quad at face {k}")
        for i, a in enumerate(f):
            b, c, d = f[(i+1)%4], f[(i+2)%4], f[(i+3)%4]
            adj[a].add(b)
            adj[b].add(a)
            across[a,b].append((d,c,k))
            across[b,a].append((c,d,k))
    rings = {n:list(paths[n]) for n in ("eye.L", "eye.R", "mouth")}
    jaw = list(reversed(paths["jaw.R"])) + list(paths["jaw.L"][1:])
    # Cutting away all three rims leaves the jaw on the outer skin. This prevents
    # a return into an eye socket or oral cavity from counting as cheek support.
    margins = {i for ids in rings.values() for i in ids}
    exterior, todo = set(), [jaw[0]]
    while todo:
        v = todo.pop()
        if v not in exterior and v not in margins:
            exterior.add(v)
            todo.extend(adj[v] - exterior - margins)
    if not set(jaw) <= exterior:
        raise ValueError("Jaw paths do not share the same exterior skin")
    for a,b,c in zip(jaw, jaw[1:], jaw[2:]):
        if b not in adj[a] or c not in adj[b] or len(adj[b]) != 4 or any(v == c for _,v,_ in across[a,b]):
            raise ValueError(f"Jaw row interrupted at {b}")
    if len(set(jaw)) != len(jaw):
        raise ValueError('Jaw repeats a vertex')

    boundary = {a for (a,b), sides in across.items() if len(sides) == 1}

    def advance(ids, used):
        rails, face_ids = {}, []
        for a,b in segments(ids):
            options = [(u,v,k) for u,v,k in across[a,b] if u in exterior and v in exterior
                       and u not in used and v not in used]
            if len(options) != 1:
                return None, f"edge {a}-{b} has {len(options)} outward continuations"
            u,v,k = options[0]
            for i,j in ((a,u),(b,v)):
                if rails.setdefault(i,j) != j:
                    return None, f"row branches at vertex {i} toward {rails[i]} and {j}"
            face_ids.append(k)
        if len(set(rails.values())) != len(ids) or len(set(face_ids)) != len(ids):
            return None, f"row folds back or shares a vertex near faces {face_ids}"
        return dict(vertices=[rails[i] for i in ids], faces=face_ids), None

    result = {}
    for name, rim in rings.items():
        used, current, rows = set(rim), rim, []
        for _ in range(3):
            row, stop = advance(current, used)
            if stop:
                break
            current = row["vertices"]
            row["poles"] = [[i,len(adj[i])] for i in current if i not in boundary and len(adj[i]) != 4]
            row["boundary"] = [i for i in current if i in boundary]
            rows.append(row)
            used.update(current)
        if not rows:
            raise ValueError(f"{name} lacks a continuous exterior support strip. {stop}")
        result[name] = dict(rows=rows, first_change=stop)
    return result

def selftest():
    def reject(fn, *args, contains):
        try:
            fn(*args)
        except ValueError as exc:
            assert contains in str(exc), str(exc)
        else:
            raise AssertionError(f"Expected rejection by {fn.__name__}")
    assert patch(4,3,4,3) == "regular_grid"
    assert patch(5,3,3,3) == "plan_redirect"
    reject(patch, 4,3,3,3, contains="Odd")
    a = [("top",4), ("shared",3), ("base",-4), ("outer",-3)]
    b = [("top2",2), ("end",3), ("base2",-2), ("shared",-3)]
    assert len(layout(dict(A=a, B=b))["perimeter"]) == 6
    reject(layout, dict(A=a,B=b,C=[b[-1],("c1",2),("c2",3),("c3",-2)]),contains="shared")
    reject(layout, dict(A=[("x",1),("x",1),("y",2)]), contains="Repeated")
    assert strip([0,1,2],[3,4,5]) == [(0,1,4,3),(1,2,5,4)]
    for count in (3,-5):
        reject(layout, dict(A=a,B=b[:-1]+[("shared",count)]), contains="shared")
    reject(strip,[1,2],[2,3],contains="disjoint")
    # Three square openings in a test grid, each with two regular collars.
    def ix(x,y):
        return y*31+x
    centers = [(7,12),(23,12),(15,6)]
    fs = [(ix(x,y),ix(x+1,y),ix(x+1,y+1),ix(x,y+1))
          for y in range(16) for x in range(30)
          if not any(u-1 <= x < u+1 and v-1 <= y < v+1 for u,v in centers)]
    paths = {"jaw.L":[ix(15+x,2) for x in range(9)],"jaw.R":[ix(15-x,2) for x in range(9)]}
    for j,(x,y) in enumerate(centers):
        rim = [ix(x+dx,y+dy) for dx,dy in ((-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0))]
        middle = list(range(600+j*20,608+j*20))
        inner = [k+8 for k in middle]
        fs += strip(inner,middle,closed=True) + strip(middle,rim,closed=True)
        paths[("eye.L","eye.R","mouth")[j]] = inner
    report = inspect(fs,paths)
    assert all(len(d["rows"])==2 and d["first_change"] for d in report.values())
    assert inspect([tuple(reversed(f)) for f in fs],paths)==report
    # A missing outer face cannot be masked by a perfect inner (socket) ring.
    socket = strip(list(range(700,708)),inner,closed=True)
    reject(inspect,fs[:-16]+fs[-15:]+socket,paths,contains="mouth lacks")
    reject(inspect,fs,dict(paths, **{"jaw.R":[ix(15,2),ix(15,3),ix(15,4)]}),contains="Jaw row")
    print("Cage flow checks passed")


if __name__ == "__main__":
    selftest()
