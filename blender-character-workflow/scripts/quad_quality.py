"""Read-only spacing audit of a full, mirrored, unsubdivided character cage."""
from collections import defaultdict
import numpy as np

def scan(points, faces):
    p=np.asarray(points,dtype=float)
    f=np.asarray(faces)
    if (p.ndim!=2 or p.shape[1]!=3 or not np.isfinite(p).all() or f.ndim!=2 or
        f.shape[1]!=4 or not len(f) or f.dtype.kind not in "iu" or f.min()<0 or f.max()>=len(p)):
        raise ValueError("Expected finite vertices and indexed quads")
    q=p[f]
    u=np.roll(q,-1,axis=1)-q
    v=np.roll(q,1,axis=1)-q
    lengths=np.linalg.norm(u,axis=2)
    with np.errstate(divide="ignore",invalid="ignore"):
        ratio=lengths.max(1)/lengths.min(1)
        # Longest incident edge divided by the altitude to it at each corner.
        cross=np.cross(u,v)
        pinch=(np.maximum(lengths**2,np.roll(lengths,1,axis=1)**2)/
               np.linalg.norm(cross,axis=2)).max(1)
    flipped=(np.einsum("ijk,ik->ij",cross,cross.sum(axis=1))<=0).any(1)
    def indices(mask):
        return np.flatnonzero(mask).tolist()
    severe=indices((ratio>=6)|~np.isfinite(ratio))
    corners=indices((pinch>=8)|~np.isfinite(pinch))
    # Each corner and each shared edge. Averaging the two triangulations
    # keeps warped quad areas invariant under cyclic face reindexing.
    cn=np.linalg.norm(cross,axis=2)
    angles=np.degrees(np.arctan2(cn,np.einsum('ijk,ijk->ij',u,v)))
    lo,hi=angles.min(1),angles.max(1)
    skew=indices((lo<40)|(hi>140))
    acute=indices((lo<30)|(hi>150))
    areas=cn.sum(axis=1)*0.25
    owners=defaultdict(list)
    for i,row in enumerate(f):
        for a,b in zip(row,np.roll(row,-1)):
            owners[tuple(sorted((int(a),int(b))))].append(i)
    jumps=[]
    extreme=[]
    density=set()
    for pair in owners.values():
        if len(pair)!=2:continue
        small,large=sorted(areas[pair])
        if small<=0:continue  # Zero area already fails the corner check.
        jump=float(large/small)
        if jump>3:
            jumps.append([*pair,round(jump,4)])
            density.update(pair)
        if jump>4:extreme.append(pair)
    jumps.sort(key=lambda row:-row[2])
    flagged=sorted(set(indices((ratio>=4)|(pinch>=6)))|set(skew)|density)
    incident=defaultdict(list)
    for i in flagged:
        for a,b in zip(f[i],np.roll(f[i],-1)):
            incident[tuple(sorted((a,b)))].append(i)
    near=defaultdict(set)
    for group in incident.values():
        for i in group:near[i].update(group)
    remaining=set(flagged)
    runs=[]
    while remaining:
        queue=[min(remaining)]
        cluster=[]
        while queue:
            i=queue.pop()
            if i in remaining:
                remaining.remove(i)
                cluster.append(i)
                queue.extend(near[i])
        if len(cluster)>=3:runs.append(sorted(cluster))
    def val(x):
        return round(float(x),4) if np.isfinite(x) else None
    return dict(faces=len(f),max_ratio=val(ratio.max()),severe=severe,pinched=corners,
                folded=indices(flipped),runs=runs,
                angle_range=[val(lo.min()),val(hi.max())],
                skew={str(i):[val(lo[i]),val(hi[i])] for i in skew},
                extreme_angles=acute,area_jumps=jumps,extreme_pairs=extreme,
                inspect={str(i):[val(ratio[i]),val(pinch[i])] for i in flagged},
                blocked=bool(severe or corners or flipped.any() or acute or extreme or runs))

def require(points, faces):
    result=scan(points, faces)
    if result["blocked"]:
        raise ValueError("Repair cage spacing, skew or folds. Inspect scan() for all face IDs. "+str(result)[:600])
    return result

