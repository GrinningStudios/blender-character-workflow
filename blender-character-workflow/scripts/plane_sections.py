"""Read-only orthographic support points for a selected head surface. NumPy only."""
import numpy as np

def extremes(points, edges, levels, cut=(0,0,1), across=(1,0,0), forward=(0,-1,0)):
    """Return [level, left, right, depth_left, depth_right] for each slice.

    Supply one isolated surface and triangle edges in a common coordinate system.
    Unit orthogonal vectors specify the slicing, screen-right and viewer directions.
    Depth tie breaks toward the viewer. Empty slices return NaNs after the level.
    """
    v = np.asarray(points, dtype=float)
    e = np.asarray(edges, dtype=int)
    basis = np.asarray([cut, across, forward], dtype=float)
    if basis.shape != (3,3) or not np.allclose(basis @ basis.T, np.eye(3), atol=1e-7):
        raise ValueError("use three orthonormal directions")
    if v.ndim != 2 or v.shape[1] != 3 or not np.isfinite(v).all():
        raise ValueError("expected finite N x 3 points")
    if e.ndim != 2 or e.shape[1] != 2 or not len(e) or e.min()<0 or e.max()>=len(v):
        raise ValueError("expected valid edge pairs")
    q = v @ basis.T
    a,b = q[e[:,0]],q[e[:,1]]
    lo = np.minimum(a[:,0],b[:,0])
    hi = np.maximum(a[:,0],b[:,0])
    out = []
    for z in levels:
        use = (lo<=z)&(hi>=z)
        start,end = a[use],b[use]
        if not len(start):
            out.append([z]+[np.nan]*4)
            continue
        delta = end-start
        flat = delta[:,0] == 0
        u = np.divide(z-start[:,0], delta[:,0], out=np.zeros(len(start)), where=~flat)
        hits = np.vstack([start+u[:,None]*delta,end[flat]])
        x,depth = hits[:,1:].T
        l,r = x.min(),x.max()
        out.append([z,l,r,depth[x==l].max(),depth[x==r].max()])
    return np.asarray(out).reshape(-1,5)

def evaluated(obj, levels, **axes):
    """Read Blender evaluated mesh in object space, including modifier results."""
    import bpy
    ref = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ref.to_mesh()
    try:
        mesh.calc_loop_triangles()
        v = np.empty((len(mesh.vertices),3), dtype='f')
        t = np.empty((len(mesh.loop_triangles),3), dtype='i')
        mesh.vertices.foreach_get("co",v.ravel())
        mesh.loop_triangles.foreach_get("vertices",t.ravel())
        edges = np.column_stack([t.ravel(),np.roll(t,1,axis=1).ravel()])
        return extremes(v,edges,levels,**axes)
    finally:
        ref.to_mesh_clear()

if __name__ == "__main__":
    p = [[-2,0,0],[2,0,0],[-1,-2,2],[1,-2,2]]
    edges = [[0,1],[0,2],[1,3],[2,3]]
    s = extremes(p,edges,[0,1,2,3])
    assert np.allclose(s[:3],[[0,-2,2,0,0],[1,-1.5,1.5,1,1],[2,-1,1,2,2]])
    assert np.isnan(s[3,1:]).all()
    assert np.allclose(extremes(p,edges,[1],across=(0,-1,0),forward=(1,0,0)),[[1,1,1,1.5,1.5]])
    print("Section tests passed")

