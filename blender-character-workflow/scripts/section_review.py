"""Blender inspection helper. Creates temporary section lines on evaluated geometry."""
import bpy
import numpy as np

def trace_sections(source,material,steps,thickness,minimum_height=None):
    """Trace X and Z plane intersections in object space. Use a temporary review scene.
    steps and thickness are in local units. Result is a static curve for the current frame.
    """
    if min(steps)<=0 or thickness<=0:
        raise ValueError('use positive dimensions')
    dg=bpy.context.evaluated_depsgraph_get()
    ref=source.evaluated_get(dg)
    me=ref.to_mesh()
    try:
        vs=np.empty((len(me.vertices),3),'f')
        me.vertices.foreach_get('co',vs.ravel())
        vs=vs.astype(float)
        me.calc_loop_triangles()
        faces=np.empty((len(me.loop_triangles),3),'i')
        me.loop_triangles.foreach_get('vertices',faces.ravel())
    finally:
        ref.to_mesh_clear()
    if minimum_height is not None:
        faces=faces[vs[faces,2].max(1)>=minimum_height]
    if not len(faces):raise ValueError('no triangles in range')
    curve=bpy.data.curves.new('Sections','CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=thickness
    curve.bevel_resolution=1
    curve.materials.append(material)
    obj=bpy.data.objects.new('Review sections',curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.matrix_world=ref.matrix_world.copy()
    for axis,step in zip((0,2),steps):
        levels=vs[faces,axis]
        lo=levels.min(1)
        hi=levels.max(1)
        for k in range(int(np.ceil(lo.min()/step)),int(np.ceil(hi.max()/step))):
            level=k*step
            f=faces[(lo<level)&(hi>=level)]
            if not len(f):continue
            i,j=f,np.roll(f,-1,axis=1)
            use=(vs[i,axis]<level)!=(vs[j,axis]<level)
            a,b=i[use],j[use]
            knots=np.sort(np.stack([a,b],axis=1),axis=1).astype(np.int64)
            keys=knots[:,0]*len(vs)+knots[:,1]
            q=vs[a]+(vs[b]-vs[a])*((level-vs[a,axis])/(vs[b,axis]-vs[a,axis]))[:,None]
            graph={}
            points={}
            for u,v,p1,p2 in zip(keys[::2],keys[1::2],q[::2],q[1::2]):
                graph.setdefault(u,set()).add(v)
                graph.setdefault(v,set()).add(u)
                points[u],points[v]=p1,p2
            for start in sorted(graph,key=lambda x:len(graph[x])):
                if not graph[start]:continue
                path=[start]
                while graph[path[-1]]:
                    last=path[-1]
                    nxt=graph[last].pop()
                    graph[nxt].discard(last)
                    path.append(nxt)
                sp=curve.splines.new('POLY')
                sp.points.add(len(path)-1)
                coords=np.asarray([points[k] for k in path])
                sp.points.foreach_set('co',np.float32(np.c_[coords,np.ones(len(path))]).ravel())
    return obj

