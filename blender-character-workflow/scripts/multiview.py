"""Orthographic multi-view geometry helpers. Requires NumPy. No scene changes."""
import numpy as np

def combine(rows, shifts, weights=None, damping=0.0):
    """rows (m,3) camera axes in local space. shifts (...,m) in object units.
    Apply scalar confidence per measurement. Zero weights ignore missing rows.
    Returns minimum norm displacement (...,3), and signed residuals.
    """
    A=np.asarray(rows,float)
    b=np.asarray(shifts,float)
    if A.ndim!=2 or A.shape[1]!=3 or b.shape[-1]!=len(A):
        raise ValueError("expected m camera rows and m shifts per point")
    w=np.ones(len(A)) if weights is None else np.asarray(weights,float)
    if w.shape!=(len(A),) or np.any(w<0) or damping<0 or not all(np.isfinite(v).all() for v in (A,b,w,damping)):
        raise ValueError("supply finite inputs and nonnegative weights")
    M=np.vstack((A*np.sqrt(w[:,None]), np.eye(3)*np.sqrt(damping)))
    x=(b*np.sqrt(w))@np.linalg.pinv(M)[:,:len(A)].T
    return x,x@A.T-b

def section(points,edges,axis,height):
    """Piecewise linear section samples including shared vertices, in model units."""
    p=np.asarray(points,float)
    i,j=np.asarray(edges,int).T
    v=p@np.asarray(axis,float)-height
    use=(v[i]<0)!=(v[j]<0)
    i,j=i[use],j[use]
    t=(v[i]/(v[i]-v[j]))[:,None]
    return p[i]+t*(p[j]-p[i])

def check_flat(objects):
    """Check uniform, light-responsive region colors in a dedicated review copy."""
    errors=[]
    for o in objects:
        if o.type!='MESH':continue
        if not o.data.materials:errors.append(o.name+' has no material')
        for mat in o.data.materials:
            tree=mat.node_tree if mat else None
            if not tree or len(tree.links)!=1:
                errors.append(o.name+' requires one direct shader link')
                continue
            link=tree.links[0]
            shader=link.from_node
            if link.to_node.type!='OUTPUT_MATERIAL' or not link.to_node.is_active_output or link.to_socket.name!='Surface' or shader.type not in ('BSDF_DIFFUSE','BSDF_PRINCIPLED'):
                errors.append(o.name+' requires Diffuse or Principled BSDF directly to Surface')
                continue
            if shader.type=='BSDF_PRINCIPLED':
                emission=shader.inputs.get('Emission Strength')
                if emission and emission.default_value!=0:
                    errors.append(o.name+' disable emission')
            if tree.animation_data and (tree.animation_data.action or len(tree.animation_data.drivers)):
                errors.append(o.name+' check animated shader values')
    return errors

def camera_rows(camera, obj, scene):
    """Blender ortho projection rows, pixels per local unit (+right, +up).
    Pass evaluated camera and object. Targets are deltas, so shift cancels.
    """
    if camera.data.type!='ORTHO':
        raise ValueError("use a local Jacobian for perspective")
    corners=np.asarray([tuple(v) for v in camera.data.view_frame(scene=scene)])
    span=np.ptp(corners[:,:2],axis=0)
    r=scene.render
    wh=np.array([r.resolution_x,r.resolution_y])*r.resolution_percentage/100
    matrix=camera.matrix_world.normalized().inverted() @ obj.matrix_world
    return np.asarray(matrix)[:2,:3]*(wh/span)[:,None]

def fair(field, edges, fixed, passes=4, fraction=.35):
    """Mild uniform neighbor diffusion on displacement only.
    fixed is a boolean vector. These displacements remain unchanged.
    For uneven sampling or large edits prefer a constrained sparse solve.
    """
    v=np.asarray(field,float).copy()
    edges=np.asarray(edges,int)
    keep=np.asarray(fixed,bool)
    if v.ndim!=2 or v.shape[1]!=3 or keep.shape!=(len(v),):
        raise ValueError('expected (n,3) and a mask of length n')
    if not 0<=fraction<=1 or passes<0 or np.any(edges<0) or np.any(edges>=len(v)):
        raise ValueError('invalid diffusion settings or vertex indices')
    i,j=np.concatenate((edges,edges[:,::-1])).T
    count=np.bincount(i,minlength=len(v))
    use=(count>0)&~keep
    for _ in range(passes):
        total=np.zeros_like(v)
        np.add.at(total,i,v[j])
        v[use]+=fraction*(total[use]/count[use,None]-v[use])
    return v

if __name__=='__main__':
    R=[[1,0,0],[0,0,1],[0,1,0],[0,0,1],[1,0,0],[0,.6,.8]]
    p=np.array([[2.,3.,-1.],[1.,0.,0.]])
    got,err=combine(R,p@np.array(R).T)
    assert np.allclose(got,p) and np.allclose(err,0)
    assert np.allclose(combine(R[:2],[2,1])[0],[2,0,1])
    assert np.allclose(combine([R[0],R[0]],[2,4])[0],[3,0,0])
    assert np.allclose(section([[0,0,-1],[2,4,1]],[[0,1]],[0,0,1],0),[[1,2,0]])
    v=fair([[0,0,0],[1,1,1],[2,2,2]],[[0,1],[1,2]],[True,True,False],1,.5)
    assert np.allclose(v[:,0],[0,1,1.5])
    print('PASS: pinned diffusion, 3D recovery, missing depth, conflicting views, section intersection')

