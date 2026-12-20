import bpy, numpy as np
if not bpy.app.background: raise RuntimeError('Use a disposable background session on the original FaceTrace 0.8 sample only')
objs=[bpy.data.objects[n] for n in ('Upper teeth','Lower teeth','Upper gums','Lower gums')]
orig={k:np.array([v.co[:] for v in k.data]) for o in objs for k in o.data.shape_keys.key_blocks}
def resize(f):
 for o in objs:
  upper=o.name.startswith('Upper')
  for k in o.data.shape_keys.key_blocks:
   a=orig[k].copy()
   if f>0:
    x,y,z=a.T
    z0=-.043 if upper else orig[objs[1].data.shape_keys.key_blocks[k.name]][:,2].max()-.001
    front=-.175 if upper else -.171
    x*=1+W/(1+(x/.015)**2)+.006
    y+=((.001+(D-.001)*np.exp(-(x/.024)**4)) if upper else .00155)+.03*(y-front)
    z[:]=z0+(z-z0)*(1.18+.10*np.exp(-(x/.022)**4))+(-1 if upper else 1)*( .0005+(J-.0005)*np.exp(-(x/.027)**4))
   k.data.foreach_set('co',a.astype('f').ravel())
  o.data.update()
 bpy.context.view_layer.update()

W,D,J=.32,.0004,.002
resize(1)
rows=[bpy.data.objects[n] for n in ('Upper teeth','Lower teeth')]
def array(k):return np.array([v.co[:] for v in k.data]).reshape(14,98,3)
def adj(o,a):
 fs=[[i%98 for i in f.vertices] for f in o.data.polygons if f.vertices[0]<98]
 trees=[BVHTree.FromPolygons(t.tolist(),fs) for t in a]
 return [i for i in range(13) if trees[i].overlap(trees[i+1])]
orig={k:array(k) for o in rows for k in o.data.shape_keys.key_blocks}
def size(w,h):
 for r,o in enumerate(rows):
  for k in o.data.shape_keys.key_blocks:
   a=orig[k].copy();cent=a.mean(1)
   v=np.gradient(cent[:,:2],axis=0);v/=np.linalg.norm(v,axis=1)[:,None]
   local=a[:,:,:2]-cent[:,None,:2]
   f=np.array([.022,.022,.017,.025,.033,.045,.043] if not r else [.022,.022,.016,.026,.05,.032,.04])
   a[:,:,:2]+=w*np.r_[f,f[::-1]][:,None,None]*v[:,None,:]*(local*v[:,None,:]).sum(2)[:,:,None]
   z=a[:,:,2];edge=z.max(1) if not r else z.min(1)
   z+=h*(z-edge[:,None])*np.exp(-(cent[:,0:1]/.026)**4)
   k.data.foreach_set('co',a.astype('f').ravel())
  o.data.update()
 bpy.context.view_layer.update()

size(1,.08)
rows=[bpy.data.objects[n] for n in ('Upper teeth','Lower teeth')]
def array(k):return np.array([v.co[:] for v in k.data]).reshape(14,98,3)
def adj(o,a):
 fs=[[i%98 for i in f.vertices] for f in o.data.polygons if f.vertices[0]<98]
 trees=[BVHTree.FromPolygons(t.tolist(),fs) for t in a]
 return [i for i in range(13) if trees[i].overlap(trees[i+1])]
orig={k:array(k) for o in rows for k in o.data.shape_keys.key_blocks}
def size(w,h):
 for r,o in enumerate(rows):
  for k in o.data.shape_keys.key_blocks:
   a=orig[k].copy();cent=a.mean(1)
   x,y,z=a.transpose(2,0,1)
   u=cent[:,0:1]
   edge=z.max(1) if not r else z.min(1)
   z+=h*(z-edge[:,None])*np.exp(-(u/.025)**4)*(1 if not r else .6)
   x+=w*x*np.exp(-(x/.024)**4)
   if r:y+=.00055*np.exp(-(x/.023)**4)
   k.data.foreach_set('co',a.astype('f').ravel())
  o.data.update()
 bpy.context.view_layer.update()



size(.095,.065)
