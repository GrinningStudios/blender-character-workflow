"""Offline starter cage generator. Use Blender in background via the included launcher."""
from pathlib import Path
import bpy, sys, numpy as np, json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from datetime import datetime

if not bpy.app.background or '--' not in sys.argv:
    raise RuntimeError('Use the launcher in a separate Blender process.')
args=sys.argv[sys.argv.index('--')+1:]
src=Path(args[0]).resolve()
base=Path(__file__).resolve().parent
profile=src.with_suffix('.profile.json')
cfg=json.loads((profile if profile.exists() else base/'profile.json').read_text(encoding='utf-8-sig'))
out=Path(args[1]) if len(args)>1 else src.parent
out=out/(src.stem+'-trace-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
out.mkdir(parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
if len(objects)!=1:raise ValueError('Supply a single upright head/bust mesh.')
source=objects[0]
m=source.data
verts=np.empty(len(m.vertices)*3,dtype=np.float32)
m.vertices.foreach_get('co',verts)
world=np.array(source.matrix_world)
v=verts.reshape(-1,3)@world[:3,:3].T+world[:3,3]
center=(v.max(0)+v.min(0))*.5
unit=np.ptp(v[:,2])/.830372*cfg['scale']
center+=unit*np.array(cfg['offset_blender_xyz'])
v=(v-center)/unit
tree=BVHTree.FromPolygons(v.tolist(),[tuple(p.vertices) for p in m.polygons],all_triangles=all(len(p.vertices)==3 for p in m.polygons))
data={}
def camera(name):
 global R,scale,origin,mid,direction
 w,h,x,y,width,a=cfg['views'][name]
 s,c=np.sin(np.radians(a)),np.cos(np.radians(a))
 R=np.array([[c,0,-s],[0,1,0],[s,0,c]])
 scale=w/width;origin=np.array([x,y]);mid=np.array([w,h])/2
 direction=Vector((-R[2,0],R[2,2],-R[2,1]))
def lift(q,probe=False):
 xy=(q-mid)*[1,-1]/scale+origin
 rays=np.column_stack((xy,np.ones(len(q))))@R
 values=[]
 for x,y,z in rays:
  hit=tree.ray_cast((x,-z,y),direction)[0]
  if hit is None and probe:values.append((np.nan,)*3);continue
  if hit is None:raise ValueError('Search region missed mesh. Adjust profile alignment or feature anchors.')
  values.append((hit.x,hit.z,-hit.y))
 return np.array(values)
def trace(key,N,search=9):
 # Sample a smooth guide through editable anchors, then find local depth changes across it.
 p=np.array(cfg['anchors'][key],float)
 u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 t=np.linspace(0,u[-1],N);i=np.searchsorted(u,t,side='right').clip(1,len(p)-1)-1
 du=np.diff(u)[i,None];a=(t-u[i])[:,None]/du
 slope=np.gradient(p,u,axis=0)
 q=p[i]+(p[i+1]-p[i])*a*a*(3-2*a)+du*a*(1-a)*((1-a)*slope[i]-a*slope[i+1])
 tangent=np.gradient(q,axis=0)
 normal=tangent[:,::-1]*[1,-1]/np.linalg.norm(tangent,axis=1)[:,None]
 d=np.arange(-search-6,search+7)
 grid=q[:,None,:]+normal[:,None,:]*d[None,:,None]
 depth=(lift(grid.reshape(-1,2),True)@R[2]).reshape(N,-1)*scale
 strength=np.abs(depth[:,12:]+depth[:,:-12]-2*depth[:,6:-6])
 scores=np.minimum(1,strength/6)-.65*(d[6:-6]/search)**2
 scores[~np.isfinite(scores)]=-10; scores[:,search]=np.maximum(scores[:,search],0)
 off=d[6:-6][scores.argmax(1)]
 off=np.convolve(off,np.array([1,4,6,4,1])/16,'same')
 off[[0,-1]]=0
 return q+off[:,None]*normal
def patch(name,rows,closed=True,sym=False):
 v=np.array([lift(q) for q in rows]);r,n,_=v.shape
 if sym:
  v[:,:,0]=np.maximum(v[:,:,0],0)
  v[:,[0,n//2],0]=0
  v[:,n//2+1:]=v[:,1:n//2][:,::-1]*[-1,1,1]
 f=[]
 for i in range(r-1):
  for j in range(n if closed else n-1):
   a=i*n+j;b=i*n+(j+1)%n;f.append([a,b,b+n,a+n])
 v=v.reshape(-1,3);f=np.array(f);a,b,c,d=v[f].transpose(1,0,2)
 if np.mean(np.cross(c-a,d-b)@R[2])<0:f=f[:,::-1]
 data[name]=[v.tolist(),f.tolist(),n]
 if not sym:data[name+' mirrored']=[(v*[-1,1,1]).tolist(),f[:,::-1].tolist(),n]
def join(a,b):return np.vstack((a,b[-2:0:-1]))
def expand(q,ds):
 t=np.roll(q,-1,0)-np.roll(q,1,0);norm=t[:,::-1]*[1,-1]/np.linalg.norm(t,axis=1)[:,None]
 for _ in range(2):
  norm=(np.roll(norm,1,0)+norm*2+np.roll(norm,-1,0))/4
  norm/=np.linalg.norm(norm,axis=1)[:,None]
 return [q+norm*d for d in ds]
# Rasterize local guides at half resolution before tracing, even if a feature later misses.
import struct,zlib,base64
def chunk(tag,buf):
 return struct.pack('>I',len(buf))+tag+buf+struct.pack('>I',zlib.crc32(tag+buf))
def guide(n):
 camera(n)
 w,h=cfg['views'][n][:2];w//=2;h//=2
 px=np.indices((h,w))[::-1].reshape(2,-1).T*2+1
 depth=(lift(px,True)@R[2]).reshape(h,w)
 dy,dx=np.gradient(depth*scale/2)
 shade=(.78+.4*dx-.67*dy)/np.sqrt(1+dx*dx+dy*dy)
 a=np.nan_to_num(60+175*shade,nan=18).clip(15,250).astype('uint8')
 stream=b''.join(b'\0'+r.tobytes() for r in a)
 png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(stream))+chunk(b'IEND',b'')
 return 'data:image/png;base64,'+base64.b64encode(png).decode()
images={key:guide(key) for key in ('eye','lip','ear','jaw')}
# New bust calibration can run before any patch is fitted.
cfg['views']['overview']=[1000,1000,0,0,.9,0]
images['overview']=guide('overview')

html=(base/'editor.html').read_text(encoding='utf8').replace('PROFILE_DATA',json.dumps(cfg).replace('<','\\u003c')).replace('IMAGE_DATA',json.dumps(images))
(out/'Adjust guides.html').write_text(html,encoding='utf8')
print('Guides:',out)

camera('eye')
a=trace('upper_lid',25)
b=trace('lower_lid',25)
# Paired closure paths with equal arc indices. Keep separate margins inside.
x=(a[:,0]+b[:,0])/2
a=np.c_[x,np.interp(x,a[:,0],a[:,1])]
b=np.c_[x,np.interp(x,b[:,0],b[:,1])]
eye=join(a,b)
def rings(name,rows,depth,sym=False):
 for i in range(3 if not sym else 7,len(rows)):
  q=rows[i]
  for _ in range(round(5*(i/9)**2) if not sym else i-6):
   q=.6*q+.2*(np.roll(q,-1,0)+np.roll(q,1,0))
  rows[i]=q
 patch(name,[rows[0],rows[0]]+rows,sym=sym)
 pos,polys,n=data[name]
 v=np.array(pos).reshape(12,n,3)
 # Remove isolated depth spikes but retain the sculpt's ridge profile.
 for _ in range(2):
  z=v[:,:,2];z[:]=.6*z+.2*(np.roll(z,1,1)+np.roll(z,-1,1))
 for i,t in [(0,1),(1,.38)]:
  v[i]=v[2]+t*.27*(v[3]-v[2])
  v[i,:,2]=v[2,:,2]-t*depth
 data[name][0]=v.reshape(-1,3).tolist()
 if not sym:data[name+' mirrored'][0]=(v.reshape(-1,3)*[-1,1,1]).tolist()
rings('Eyelid',expand(eye,[0,6,13,23,36,51,68,86,107,131]),.003)

camera('lip')
seam=trace('seam',15,7)
upper=trace('upper_lip',15)
lower=trace('lower_lip',15)
def mouth(a,b):return np.vstack((a,b[-2::-1],(b[1:]*[-1,1]+[640,0]),(a[-2:0:-1]*[-1,1]+[640,0])))
start=mouth(seam-[0,1.5],seam+[0,1.5]);start[[14,42],1]+=1.5
end=mouth(upper,lower)
rings('Lips',[(1-t)*start+t*end for t in [0,.12,.28,.48,.69,.87]]+expand(end,[0,15,38,70]),.009,True)

# Fit a wider, closed transition from the lip contour toward the cheeks and chin.
# Coordinates are relative to the calibrated lip window, in units of its width.
def extend_mouth():
 pos,faces,n=data['Lips']
 v=np.array(pos).reshape(-1,n,3)
 guide=np.array([[0,0,33],[2,14,35],[4,27,48],[6,42,57],[8,62,57],[10,83,51],[12,101,33],[14,108,5],[16,99,-13],[18,83,-24],[20,65,-33],[22,47,-42],[24,30,-51],[26,14,-58],[28,0,-61]],float)
 u=np.minimum(np.arange(n),n-np.arange(n))
 outer=np.array([np.interp(u,guide[:,0],guide[:,i]) for i in (1,2)]).T
 outer[29:,0]*=-1
 for _ in range(2):outer=.5*outer+.25*(np.roll(outer,1,0)+np.roll(outer,-1,0))
 outer=outer*cfg['views']['lip'][4]/126+origin
 extra=[]
 for fraction in [.11,.245,.405,.59,.79,1.]:
  coords=v[-1,:,:2]*(1-fraction)+outer*fraction
  row=lift((coords-origin)*[scale,-scale]+mid)
  row[29:]=row[27:0:-1]*[-1,1,1]
  row[[0,28],0]=0
  extra.append(row)
  first=len(pos)
  faces.extend([[i+n for i in poly] for poly in faces[-n:]])
  pos.extend(row.tolist())
extend_mouth()


if not cfg.get('face_only',False):
 camera('ear')
 ear=trace('ear',45,12)[:-1]
 patch('Ear rim',expand(ear,[-10,0,6,11]))
 camera('jaw')
 j=trace('jaw',32,13)
 t=np.gradient(j,axis=0);norm=t[:,::-1]*[1,-1]/np.linalg.norm(t,axis=1)[:,None]
 patch('Jaw',[j+norm*d for d in [-5,0,10,22]],False)
 axis=np.array([.6,.8,0]);across=np.array([.8,-.6,0]);back=np.array([0,0,-1.])
 pivot=axis*.286-across*.055+back*.028
 def shoot(origin,d):
  x,y,z=origin;u,v,w=d
  hit=tree.ray_cast((x,-z,y),(u,-w,v))[0]
  return np.array([hit.x,hit.z,-hit.y]) if hit else np.full(3,np.nan)
 def sections(N):
  for a in np.arange(N)*2*np.pi/N:
   r=across*np.cos(a)+back*np.sin(a)
   D=(axis+r)/np.sqrt(2)
   offsets=np.arange(-40,181,2)
   hits=np.array([shoot(pivot+.0005*d*(r-axis)+D*.35,-D) for d in offsets])
   yield hits,r
 # Measure section curvature along the skull-to-ear transition.
 N=48
 starts=[];strip=[]
 for k,(hits,r) in enumerate(sections(N)):
  a=k*2*np.pi/N
  u=np.arange(-40,181,2)
  expected=np.interp(k,np.arange(13)*4,[128,88,78,77,76,76,80,90,92,86,87,123,128])
  near=np.where(np.abs(u-expected)<=12)[0]
  curvature=np.linalg.norm(hits[near-4]+hits[near+4]-2*hits[near],axis=1)
  best=u[near[np.nanargmax(curvature-.000003*(u[near]-expected)**2)]]
  starts.append(best)
  strip.append((r,hits))
 for _ in range(3):starts=(np.roll(starts,1)+2*np.array(starts)+np.roll(starts,-1))/4
 rings=[]
 for step in np.linspace(0,1,7):
  row=[]
  for k,(r,hits) in enumerate(strip):
   inner=np.interp(k,np.arange(13)*4,[90,48,36,36,36,38,41,58,76,78,67,87,90])
   d=(1-step)*inner+step*min(169,starts[k]+43)
   D=(axis+r)/np.sqrt(2)
   row.append(shoot(pivot+.0005*d*(r-axis)+D*.35,-D))
  rings.append(row)
 rings=np.array(rings)
 if not np.isfinite(rings).all():raise ValueError('Ear base outside profile.')
 f=[]
 for i in range(6):
  for k in range(N):
   a=i*N+k;b=i*N+(k+1)%N
   f.append([a,a+N,b+N,b])
 root=rings.reshape(-1,3)
 data['Ear base']=[root.tolist(),f,N]
 data['Ear base mirrored']=[(root*[-1,1,1]).tolist(),np.array(f)[:,::-1].tolist(),N]
 
# Bridge the lower part of the outer mouth loop to the mandible, sharing the boundary vertices.
bridge=None
if 'Jaw' in data:
 jaw=np.array(data.pop('Jaw')[0]).reshape(4,32,3)[::-1]
 data.pop('Jaw mirrored')
 def project(q):
  x,y,z=q
  loc=tree.find_nearest((x,-z,y))[0]
  return np.array([loc.x,loc.z,-loc.y])
 # Build a symmetric strip across the chin. Its outer columns rise along the cheek.
 arc=[0,1,2,3,5,7,9,11,13,15,17,19,21,24,27,30]
 lines=[]
 for k,band in enumerate(jaw):
  tip=project([0,-.117-.005*k,.188-.004*k])
  row=np.vstack([[project(t*band[0]+(1-t)*tip) for t in [0,1/3,2/3]],band[arc]])
  row[0,0]=0
  lines.append(row)
 lip=np.array(data['Lips'][0])[-56:]
 top=lip[28:9:-1]
 half=np.array([top]+[[project((1-t)*a+t*b) for a,b in zip(top,lines[0])] for t in [.16,.32,.48,.64,.81]]+lines)
 for _ in range(8):
  new=half.copy()
  for i in range(1,len(half)):
   for j in range(18):
    lateral=(half[i,j+1]+half[i,j-1])/2 if j else half[i,1]*[0,1,1]
    dest=lateral if i==len(half)-1 else .5*lateral+.25*(half[i+1,j]+half[i-1,j])
    new[i,j]=project(.57*half[i,j]+.43*dest)
  half=new;half[:,0,0]=0
 bridge=np.concatenate([half[1:,::-1],half[1:,1:]*[-1,1,1]],axis=1)
 # Insert directly after Lips so validation can cover the unified lower face.
 ordered={}
 for name,values in data.items():
  ordered[name]=values
  if name=='Lips':
   ordered['Cheeks and chin']=[bridge.reshape(-1,3).tolist(),[],37]
 data=ordered


# Combine the nine intentionally separate patches into one editable object.
vertices=[];faces=[];groups={}
for name,(pos,polys,count) in data.items():
 i=len(vertices);vertices.extend((x,-z,y) for x,y,z in pos)
 faces.extend(tuple(i+j for j in f) for f in polys)
 groups[name]=list(range(i,len(vertices)))
if bridge is not None:
 strip=np.vstack((np.array(groups['Lips'][-56:])[10:47],np.array(groups['Cheeks and chin']).reshape(-1,37)))
 for up,down in zip(strip,strip[1:]):
  faces.extend([(int(a),int(b),int(d),int(c)) for a,b,c,d in zip(up,up[1:],down,down[1:])])

mesh=bpy.data.meshes.new('Feature rings')
mesh.from_pydata(vertices,[],faces);mesh.update()
if mesh.validate():raise ValueError('Invalid mesh')
mesh.use_mirror_x=True
obj=bpy.data.objects.new('FaceTrace | trial patches',mesh)
bpy.context.collection.objects.link(obj)
obj.location=center;obj.scale=(unit,)*3
for name,ids in groups.items():obj.vertex_groups.new(name=name).add(ids,1,'REPLACE')
if bridge is not None:
 for part,indices in [('Chin',strip[1:,12:25]),('Cheek.L',strip[:,:12]),('Cheek.R',strip[:,25:])]:
  obj.vertex_groups.new(name=part).add(indices.astype(int).flatten().tolist(),1,'REPLACE')
# Demonstration shape keys, disabled at rest. No deformation of the high-poly reference.
obj.shape_key_add(from_mix=False,name='Basis')
if not cfg.get('face_only',False):
 weights=np.array([1,.91,.72,.47,.22,.055,0])
 for sign,name in [(1,'Ear base'),(-1,'Ear base mirrored')]:
  group=obj.vertex_groups.new(name='Bend '+name)
  for i,weight in enumerate(weights):group.add(groups[name][i*N:(i+1)*N],float(weight),'REPLACE')
 # Relax edge and diagonal lengths between the rigid moving ear and the fixed skull.
 edges=np.unique(np.sort(np.vstack([np.array(f)[:,[i,(i+j)%4]] for i in range(4) for j in (1,2)]),axis=1),axis=0)
 aa,bb=edges.T
 target=np.linalg.norm(root[aa]-root[bb],axis=1)
 def rotate(points,angle):
  v=points-pivot
  return pivot+v*np.cos(angle)+np.cross(across,v)*np.sin(angle)+np.outer(v@across,across)*(1-np.cos(angle))
 def bend(degrees):
  rad=np.radians(degrees)
  q=rotate(root,rad*weights.repeat(N)[:,None])
  initial=q.copy()
  for _ in range(65):
   diff=q[aa]-q[bb];dist=np.linalg.norm(diff,axis=1)
   force=diff*(1-target/np.maximum(dist,1e-10))[:,None]
   delta=.09*(initial-q)
   np.add.at(delta,aa,-force);np.add.at(delta,bb,force)
   delta[:N]=0;delta[-N:]=0
   q+=.16*delta
  return q
 for degrees in [-5,5]:
  key=obj.shape_key_add(from_mix=False,name='Test tilt '+str(degrees))
  bent=bend(degrees)
  rim=rotate(np.array(data['Ear rim'][0]),np.radians(degrees))
  for sign,suffix in [(1,''),(-1,' mirrored')]:
   for region,points in [('Ear base',bent),('Ear rim',rim)]:
    for idx,q in zip(groups[region+suffix],points):
     key.data[idx].co=(sign*q[0],-q[2],q[1])

# Coordinates are in the normalized, face-forward frame until Blender conversion.
def pose(part,label,P):
 k=obj.data.shape_keys.key_blocks.get(label)
 if k is None:k=obj.shape_key_add(from_mix=False,name=label)
 for idx,(x,y,z) in zip(groups[part],P.reshape(-1,3)):k.data[idx].co=(x,-z,y)
def neutral(name):
 return np.array(data[name][0]).reshape(-1,data[name][2],3)
def paired(n):
 return np.arange(1,n//2),np.arange(n-1,n//2,-1)
E=neutral('Eyelid')
U,L=paired(48)
fall=np.r_[1,1,np.linspace(1,0,10)][:,None]
def eyelids(label,degree,lower=.24,one=False,brow=0):
 p=E.copy()
 gap=E[2,U]-E[2,L]
 for ids,fac in [(U,lower-1),(L,lower)]:
  dist=np.linalg.norm(E[:,ids,:2]-E[2:3,ids,:2],axis=2)
  flow=1-.78*dist/np.maximum(dist[-1],.001)
  flow[:3]=1
  p[:,ids,:]+=flow[:,:,None]*gap[None,:,:]*fac*degree
  # Smooth convex lid travel with maximum clearance mid-blink.
  f=flow*fac*degree
  p[:,ids,2]+=8*gap[:,1]**2*np.abs(f)*(1-np.abs(f))
 if brow:
  p[:,:,1]+=brow*(1-fall)**1.6*np.maximum(0,np.sin(np.arange(48)*np.pi/24))
 pose('Eyelid',label,p)
 if not one:pose('Eyelid mirrored',label,p*[-1,1,1])
eyelids('Half blink',.5)
eyelids('Blink',1)
eyelids('Wink',1,one=True)
eyelids('Squint',.58,.71)
eyelids('Wide eyes',-.24,.28)
eyelids('Brow lift',0,brow=.009)
M=neutral('Lips')
top=np.arange(-13,14)%56;bot=(28-top)%56
def mouth_pose(label,opening=0,width=1,corner=0,push=0):
 p=M.copy()
 # Pair the upper and lower seal. Use a smooth aperture profile for vowels.
 arc=np.cos(np.arange(-13,14)*np.pi/28)
 mid=(M[2,top]+M[2,bot])/2
 for ids,ratio in [(top,.18),(bot,-.82)]:
  dest=mid.copy()
  if label=='Speech O':dest[:,1]=mid[:,1]*.88+mid[:,1].mean()*.12;arc=arc**.89
  dest[:,1]+=opening*ratio*arc
  delta=dest-M[2,ids]
  p[:12,ids]+=delta[None,:,:]*(1-.42*(1-fall[:,:,None]))
 spread=np.abs(p[:,:,0])/.04
 p[:,:,1]+=corner*np.minimum(1,spread)**2
 p[:,:,0]*=width
 p[:12,:,2]+=push*(1-.25*(1-fall)**3)
 # Keep the driven lip margin, ease movement across the surrounding tissue.
 old=p[:12]-M[:12]
 # Transition into lower cheek, with continued movement at the chin on jaw opening.
 s=np.array([.11,.245,.405,.59,.79,1.])[:,None,None]
 endmove=np.zeros_like(old[-1])
 lower=np.clip((M[2,0,1]-M[-1,:,1])/.055,0,1)
 endmove[:,1]=-opening*.70*lower
 endmove[:,2]=-opening*.19*lower
 # Blend expressive movement into the upper cheek on smile, EE and frown.
 side=np.clip(np.abs(M[-1,:,0])/.1,0,1)**2
 endmove[:,1]+=corner*.36*side
 if width>1:endmove[:,0]+=.20*(width-1)*M[-1,:,0]*side
 wrap=old[-1].copy()
 # Let the cheek follow a fraction of the corners on rounded vowels.
 if width<.9:
  endmove[:,0]=wrap[:,0]*.46
  endmove[:,2]=wrap[:,2]*.48
  old=p[:12]-M[:12]
  wrap=old[-1].copy()
 p[12:]=M[12:]+(1-s)*wrap+s*endmove
 # Gentle relaxation of displacement only, preserving the crease and the seal.
 shift=p-M
 for _ in range(4):
  avg=.25*(np.roll(shift,1,0)+np.roll(shift,-1,0)+np.roll(shift,1,1)+np.roll(shift,-1,1))
  shift[6:-1]=.65*shift[6:-1]+.35*avg[6:-1]
 p=M+shift
 pose('Lips',label,p)


 if bridge is not None:
  delta=shift[-1,10:47]
  taper=np.clip((.105-bridge[:,:,1])/.16,0,1)*np.clip((.025+bridge[:,:,2])/.17,0,1)
  jaw_move=np.zeros_like(bridge)
  jaw_move[:,:,1]=-.77*opening*taper
  jaw_move[:,:,2]=-.21*opening*taper
  dist=np.linalg.norm(np.diff(np.concatenate([M[-1:,10:47],bridge]),axis=0),axis=2).cumsum(0)
  t=(dist/np.maximum(dist[-1],1e-6))[:,:,None]
  pose('Cheeks and chin',label,bridge+delta[None,:,:]*(1-t)+jaw_move*t)


mouth_pose('Seal')
mouth_pose('Jaw open',.029)
mouth_pose('Smile',.006,1.16,.010)
mouth_pose('Frown',0,.98,-.008)
mouth_pose('Pucker',.005,.71,0,.013)
mouth_pose('Speech O',.026,.62,0,.012)
mouth_pose('Speech EE',.008,1.18,.004)




def analyze(V,F):
 from mathutils.bvhtree import BVHTree
 report={}
 for label,target in V.items():
  if label.startswith('Test'):continue
  eye=label in ['Blink','Half blink','Wink','Wide eyes','Brow lift','Squint']
  start,n=(0,48) if eye else (1152,56)
  f=F[(F.min(1)>=start)&(F.max(1)<start+(12*n if eye else 18*n+(333 if bridge is not None else 0)))]-start
  base=V['Basis'][start:start+(12*n if eye else 18*n+(333 if bridge is not None else 0))]
  def props(v):
   t=v[f];a,b,c,d=t.transpose(1,0,2)
   return np.cross(c-a,d-b),np.linalg.norm(np.roll(t,1,axis=1)-t,axis=2)
  ref,l0=props(base)
  rows=[]
  for t in [0,.25,.5,.75,1]:
   v=base*(1-t)+target[start:start+(12*n if eye else 18*n+(333 if bridge is not None else 0))]*t
   normals,length=props(v)
   surface=BVHTree.FromPolygons(v.tolist(),f.tolist())
   pairs=[(i,j) for i,j in surface.overlap(surface) if i<j and not set(f[i])&set(f[j])]
   interior=0
   if pairs:
    cells=v[f];mid=cells.mean(1,keepdims=True)
    inset=BVHTree.FromPolygons((mid+(cells-mid)*.999).reshape(-1,3).tolist(),np.arange(len(f)*4).reshape(-1,4).tolist())
    interior=sum(1 for i,j in inset.overlap(inset) if i<j and not set(f[i])&set(f[j]))
   ring=v[2*n:3*n]
   top=np.arange(1,24) if eye else np.arange(-13,14)%56
   bot=(-top)%n if eye else (28-top)%n
   gap=np.linalg.norm(ring[top]-ring[bot],axis=1)
   flips=np.where(np.sum(normals*ref,axis=1)<=0)[0]
   rows.append(dict(value=t,interior_hits=interior,flipped=len(flips),overlap_candidates=len(pairs),min_ratio=float((length/l0).min()),max_ratio=float((length/l0).max()),max_gap=float(gap.max()),area_ratio=float(np.linalg.norm(normals,axis=1).sum()/np.linalg.norm(ref,axis=1).sum())))
  print(label,'flip',max(r['flipped'] for r in rows),'overlap',[r['overlap_candidates'] for r in rows],'ratio',round(rows[-1]['min_ratio'],2),round(rows[-1]['max_ratio'],2),'gap',round(rows[-1]['max_gap'],6),'pairs',pairs[:3],flips[:6])
  report[label]=rows
 return report
# Record near-contact candidates separately from intersections of slightly inset quads.


V={k.name:np.array([(v.co.x,v.co.z,-v.co.y) for v in k.data]) for k in obj.data.shape_keys.key_blocks}
np.savez_compressed(out/'cage.npz',faces=np.array(faces),**V)
isolation={}
for label,arr in V.items():
 if label.startswith('Test'):allowed=['Ear rim','Ear rim mirrored','Ear base','Ear base mirrored']
 elif label in ['Half blink','Blink','Squint','Wide eyes','Brow lift','Wink']:allowed=['Eyelid'] if label=='Wink' else ['Eyelid','Eyelid mirrored']
 else:allowed=['Lips','Cheeks and chin']
 mask=np.ones(len(arr),bool)
 for name in allowed:mask[groups.get(name,[])]=False
 drift=float(np.abs(arr[mask]-V['Basis'][mask]).max())
 isolation[label]=drift
 if drift>1e-7:raise ValueError('Unexpected movement: '+label)
(out/'isolation.json').write_text(json.dumps(isolation,indent=2))
report=analyze(V,np.array(faces))
(out/'motion-tests.json').write_text(json.dumps(report,indent=2))
for block in obj.data.shape_keys.key_blocks:block.value=0.0
obj.active_shape_key_index=0

warnings=[]
for label,stages in report.items():
 if any(r['interior_hits'] or r['flipped'] or r['max_ratio']>1.65 or r['min_ratio']<.45 for r in stages):
  warnings.append(label)
status='Inspect these poses: '+', '.join(warnings) if warnings else 'No threshold warnings. Visually check fit and contact.'
print(status)
(out/'Review.txt').write_text(status+'\nVisual fit is not scored. Inspect eyelid and lip alignment on the reference. See motion-tests.json.')
source.hide_set(True);source.hide_render=True
obj.show_in_front=False;obj.display_type='SOLID';obj.show_wire=True;obj.show_all_edges=True
source.name='Reference | toggle eye to isolate loops'
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True);bpy.context.view_layer.objects.active=obj
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;view=space.region_3d
  view.view_location=center+unit*np.array([0,0,.08]);view.view_distance=unit*.95
  view.view_rotation=(.70710678,.70710678,0,0);view.view_perspective='ORTHO'
  space.overlay.show_floor=False;space.overlay.show_axis_x=False;space.overlay.show_axis_y=False
(out/'connections.json').write_text(json.dumps({'groups':groups,'faces':faces}))
(out/'patches.json').write_text(json.dumps(data))
(out/'profile-used.json').write_text(json.dumps(cfg,indent=2))
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Feature loops.blend'))
print('SAVED',out,len(faces),'quads')







