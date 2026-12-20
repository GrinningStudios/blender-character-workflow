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
# Fit in normalized head coordinates. Preserve the traced opening in front projection.
def fit_orbit(v):
 rim=v[2];width=np.ptp(rim[:,0])
 if width<1e-4:raise ValueError('Missing eyelid opening')
 # Bound sphere by nasal midline, lateral canthus and lower skin clearance.
 medial,lateral=rim[0],rim[len(rim)//2]
 opt=cfg.get('eye_fit',{})
 c=np.array([medial[0]+width*opt.get('offset',.335),rim[:,1].mean()+width*opt.get('height',.16),0.])
 r=min(c[0]-.018*width,width*opt.get('radius',.72))
 rho=np.linalg.norm(rim[:,:2]-c[:2],axis=1)
 if r<=rho.max()+width*.009:raise ValueError('Eye sphere misses a corner. Adjust eye_fit or use a convex shell.')
 c[2]=np.median(rim[:,2]-np.sqrt(r*r-rho*rho))-width*opt.get('recess',.045)
 return c,r,width
def eye_norm(a):return np.linalg.norm(a,axis=-1,keepdims=True)
def eye_ray(a):return a/np.maximum(eye_norm(a),1e-10)
def seat(v):
 c,r,w=fit_orbit(v)
 old=v.copy()
 ray=eye_ray(v[2]-c)
 # Set outward thickness and bury the inner rail just inside the ocular support.
 delta=c+ray*(r+.043*w)-v[2]
 for j in range(2,11):
  v[j]+=delta*(1-((j-2)/9)**1.35)**2
  if j>2:v[j]+=eye_ray(v[j]-c)*np.maximum(0,r+.041*w-eye_norm(v[j]-c))
 for i,t in [(0,-.021),(1,.018)]:
  v[i]=c+eye_ray(v[2]-c)*(r+t*w)
 print('Eye support',c,r,'maximum rim shift',eye_norm(v[2]-old[2]).max())
 return c,r,w

def wrap_lids(E,degree,lower):
 c,r,w=orbit
 p=E.copy()
 U,L=paired(48)
 # Follow the same meeting arc from either side. Rotate supporting strips with the rim.
 start=eye_ray(E[2,U]-c);end=eye_ray(E[2,L]-c)
 axis=eye_ray(np.cross(start,end))
 angle=np.arccos(np.clip((start*end).sum(1,keepdims=True),-1,1))
 for ids,fac in [(U,1-lower),(L,-lower)]:
  v=E[:,ids]-c
  travel=np.cumsum(eye_norm(np.diff(v[2:],axis=0))/eye_norm(v[3:]),axis=0)
  f=np.ones((12,len(ids),1));f[3:]=1-travel/travel[-1]
  f[0]=.91;f[1]=.97
  a=angle*degree*fac*f
  p[:,ids]=c+v*np.cos(a)+np.cross(axis,v)*np.sin(a)+axis*(axis*v).sum(2,keepdims=True)*(1-np.cos(a))
 return p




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
 global orbit
 if name=="Eyelid":orbit=seat(v)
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
 # Ear placement uses the calibrated section axis.
 # The connected shell supersedes the floating outline.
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

# Sew each socket to the lower face. Shared centerline and shared edge indices.
surface_end=len(vertices)
def xyz(i):
 x,y,z=vertices[i];return np.array([x,z,-y])
def put(q):
 x,y,z=q;vertices.append((float(x),float(-z),float(y)));return len(vertices)-1
camera('eye')
def front(xy):
 return lift((np.array(xy)-origin)*[scale,-scale]+mid)
lip=groups['Lips'][-56:]
low=lip[:11]+(strip[1:4,0].tolist() if bridge is not None else [])
high=groups['Eyelid'][-48:]
high=[high[-i%48] for i in range(len(low)+9 if bridge is not None else 18)]
nose=front([[xyz(high[0])[0]*i/3,xyz(high[0])[1]+.009*(1-i/3)] for i in range(3)])
startfaces=len(faces)
top=[put(q) for q in nose]+high
assert len(top)==len(low)+(12 if bridge is not None else 10)
# Two-to-four quad transitions between the coarser lower face and the socket.
def interpolate(ids,u):
 return np.array([np.interp(u,np.linspace(0,1,len(ids)),np.array([xyz(i) for i in ids])[:,j]) for j in range(2)]).T
def row(u,t):
 return [put(q) for q in front(interpolate(low,u)*(1-t)+interpolate(top,u)*t)]
def sew(a,b):
 for x,y,z,w in zip(a,a[1:],b,b[1:]):faces.append((x,y,w,z))
rows=[low]
for t in [.094,.19]:
 rows.append(row(np.linspace(0,1,len(low)),t));sew(*rows[-2:])
u=np.r_[np.arange(25)*.5,13.] if len(low)==14 else np.linspace(0,10,21)
u=u/(len(low)-1)
# Increase density in all but the last lateral column.
dense=row(u,.35)
for j in range(0,12 if bridge is not None else 10,2):
 a,b,c=rows[-1][j:j+3];g,h,i,k,l=dense[2*j:2*j+5]
 faces.extend([(a,b,h,g),(b,c,l,k),(b,k,i,h)])
if bridge is not None:sew(rows[-1][-2:],dense[-2:])
rows.append(dense)
for t in [.44,.53,.62,.71,.80,.89]:
 rows.append(row(u,t));sew(*rows[-2:])
sew(rows[-1],top);rows.append(top)
# Redistribute transition vertices without moving the existing eye or mouth edges.
links={}
for face in faces[startfaces:]:
 for i,j in zip(face,face[1:]+face[:1]):
  links.setdefault(i,set()).add(j);links.setdefault(j,set()).add(i)
centerline=[r[0] for r in rows]
free=[j for r in rows[1:-1] for j in r[1:-1]]
for _ in range(12):
 xy=np.array([xyz(i) for i in range(len(vertices))])[:,:2]
 newxy=np.array([.45*xy[i]+.55*xy[list(links[i])].mean(0) for i in free])
 for i,(x,y,z) in zip(free,front(newxy)):vertices[i]=(x,-z,y)
# Replace the nose grid with concentric alar and nostril rings.
def alar_patch():
 global centerline,locked
 cut=6
 inner=set(i for k,r in enumerate(rows[:cut+1]) for i in r[:5 if k<3 else 9])
 faces[startfaces:]=[f for f in faces[startfaces:] if not set(f)<=inner]
 bound=low[:4]+[r[4 if k<3 else 8] for k,r in enumerate(rows[:cut])]+rows[cut][8:0:-1]+centerline[cut:0:-1]
 # Project obliquely from underneath to capture the underside of the tip.
 axes=np.array([[1,0,0],[0,.8,.6],[0,-.6,.8]])
 def cast(points):
  out=[]
  for x,y in points:
   h=tree.ray_cast((x,-(.6*y+.8),.8*y-.6),(0,.8,.6))[0]
   if h is None:raise ValueError('Nose guide missed the surface')
   out.append((h.x,h.y,h.z))
  return out
 def local(i):return (axes@xyz(i))[:2]
 for i,j in enumerate(centerline[1:cut],1):
  vertices[j]=cast([(1-i/cut)*local(bound[0])+i/cut*local(centerline[cut])])[0]
 edge=np.array([local(i) for i in bound])
 # Profile-relative search in the subnasal region.
 anchor=local(bound[0])+np.array([.0128,.0166])*cfg['views']['lip'][4]/.126
 theta=np.unwrap(np.arctan2(*(edge-anchor).T[::-1]))
 t=theta[0]+np.arange(24)*np.pi/12
 aim=np.c_[np.cos(t),np.sin(t)]
 radius=np.array([.0047,.0035])*cfg['views']['lip'][4]/.126
 aim=aim*radius
 aim[:,1]+=aim[:,0]*.50
 def make(points):
  new=list(range(len(vertices),len(vertices)+len(points)))
  vertices.extend(cast(points));return new
 prev=bound
 for factor in [.20,.40,.59,.75,.86,.94,1]:
  uv=(1-factor)*edge+factor*(anchor+aim)
  nxt=make(uv)
  sew(prev+prev[:1],nxt+nxt[:1]);prev=nxt
 # Six by six curved quad fill follows the sculpted recess without piercing it.
 grid=np.zeros((7,7),int)
 path=[(0,i) for i in range(6)]+[(i,6) for i in range(6)]+[(6,i) for i in range(6,0,-1)]+[(i,0) for i in range(6,0,-1)]
 q=np.zeros((7,7,2))
 for idx,loc in enumerate(path):grid[loc]=prev[idx];q[loc]=uv[idx]
 q[1:6,1:6]=anchor
 for _ in range(80):q[1:6,1:6]=(q[:-2,1:6]+q[2:,1:6]+q[1:6,:-2]+q[1:6,2:])/4
 grid[1:6,1:6]=np.array(make(q[1:6,1:6].reshape(-1,2))).reshape(5,5)
 for a,b in zip(grid,grid[1:]):sew(a.tolist(),b.tolist())
 # Discard superseded grid points before reflection.
 used=sorted({i for face in faces[startfaces:] for i in face if i>=surface_end})
 remap={j:surface_end+i for i,j in enumerate(used)}
 vertices[surface_end:]=[vertices[i] for i in used]
 faces[startfaces:]=[tuple(remap.get(i,i) for i in f) for f in faces[startfaces:]]
 locked=set(remap[int(i)] for i in grid.ravel())
 centerline=[remap.get(i,i) for i in centerline]
alar_patch()

mir={a:b for a,b in zip(high,[groups['Eyelid mirrored'][-48:][(-i)%48] for i in range(len(high))])}
mir.update(dict(zip(low,[lip[-i%56] for i in range(11)]+(strip[1:4,-1].tolist() if bridge is not None else []))))
for i in range(surface_end,len(vertices)):
 mir[i]=i if i in centerline else put(xyz(i)*[-1,1,1])
faces.extend([tuple(mir[i] for i in reversed(f)) for f in faces[startfaces:]])
# Relax surface spacing in 3D. Lock the original borders and the small nostril rims.
def relax_nose():
 adj={}
 for f in faces[startfaces:]:
  for a,b in zip(f,f[1:]+f[:1]):
   adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
 for _ in range(2):locked.update(set().union(*(adj[i] for i in list(locked))))
 points=np.array(vertices)
 movable=[]
 for i in range(surface_end,len(points)):
  x,z,y=points[i]
  if abs(x)<.066 and y<.075 and len(adj[i])>=4 and i not in locked:movable.append(i)
 for _ in range(18):
  revised=points.copy()
  for i in movable:
   x,z,y=points[i]
   weight=.51*min(1,(.066-abs(x))/.026,(.075-y)/.016)
   p=points[list(adj[i])]
   distance=np.linalg.norm(p-points[i],axis=1)
   goal=np.average(p,axis=0,weights=distance**.5)
   q=points[i]+weight*(goal-points[i])
   hit=tree.find_nearest(q)[0]
   if abs(x)<1e-8:hit.x=0
   revised[i]=hit
  points=revised
 for i in movable:
  if points[i,0]>=0:vertices[i]=tuple(points[i])
 for i,j in mir.items():
  if i>=surface_end and i!=j:
   x,z,y=vertices[i];vertices[j]=(-x,z,y)
relax_nose()


groups['Midface']=list(range(surface_end,len(vertices)))
# Interior shell follows the inner lip return, flares into the oral cavity and closes at the back.
oral_start=len(vertices)
entry=groups['Lips'][:56]
mouth0=np.array([xyz(i) for i in entry])
unitmouth=cfg['views']['lip'][4]/.126
cen=mouth0.mean(0)
angle=np.arange(56)*2*np.pi/56
angle-=.14*np.sin(2*angle)
def cavity(op,opened):
 # Rounded rectangular back grid. Start at top center and walk clockwise.
 ring=[(x,0) for x in range(9,18)]+[(18,y) for y in range(10)]+[(x,10) for x in range(18,0,-1)]+[(0,y) for y in range(10,0,-1)]+[(x,0) for x in range(9)]
 def back(x,y):
  a=(x-9)/9;b=(5-y)/5
  return cen+np.array([.036*a*np.sqrt(1-.40*b*b),.021*b-.005,-.086+.006*(a*a+b*b)])*unitmouth+[0,-opened*.21*(1-b),0]
 rear=np.array([back(x,y) for x,y in ring])
 layers=[]
 for depth,w,h,blend in [(.002,.041,.019,.48),(.005,.047,.024,1),(.014,.051,.027,1),(.028,.051,.029,1),(.046,.052,.029,1),(.064,.049,.026,1)]:
  a=np.sin(angle);b=np.cos(angle)
  target=cen+unitmouth*np.c_[a*w,b*h-.002,np.full(56,-depth)-min(.028,.076-depth)*(.35*a**2+.65*a**8)]
  target[:,1]-=opened*.19*(1-b)
  q=(1-blend)*op+blend*target
  influence=np.interp(depth,[.002,.005,.014,.028,.046,.064],[.78,.62,.43,.22,.08,0])
  q+=(op-mouth0)*((influence-(1-blend))*((.6+.4*a[:,None]**4) if opened in (.005,.026) else a[:,None]**4))
  q[:,1]-=(op-mouth0)[:,1]*a**6*np.interp(depth,[.002,.005,.014,.028],[.27,.19,.09,0])
  layers.append(q)





 return np.vstack(layers+[rear,np.array([back(x,y) for y in range(1,10) for x in range(1,18)])]),ring
oral,perimeter=cavity(mouth0,0)
groups['Mouth interior']=[put(q) for q in oral]
inside=np.array(groups['Mouth interior'][:392]).reshape(7,56)
a=np.array(entry)
for b in inside:
 for j in range(56):faces.append((int(a[j]),int(a[j-1]),int(b[j-1]),int(b[j])))
 a=b
grid=dict(zip(perimeter,map(int,inside[-1])))
grid.update(zip([(x,y) for y in range(1,10) for x in range(1,18)],groups['Mouth interior'][392:]))
for y in range(10):
 for x in range(18):faces.append((grid[x,y],grid[x,y+1],grid[x+1,y+1],grid[x+1,y]))

cavity_faces=faces[-572:]
oldcount=len(faces)
if bridge is not None:
 from collections import defaultdict
 reflect=np.array([-1,1,1])
 lookup={tuple(np.round(xyz(i),6)):i for i in range(len(vertices))}
 twin={}
 def mirror(i):
  if i not in twin:
   q=xyz(i)*reflect
   j=lookup.get(tuple(np.round(q,6)))
   if j is None:j=i if abs(q[0])<1e-8 else put(q)
   twin[i]=j;twin[j]=i
  return twin[i]
 def panels(a,b,closed=False):
  for j in range(0 if closed else 1,len(a)):faces.append((a[j-1],a[j],b[j],b[j-1]))
 def relax(P,times,wrap=True):
  for _ in range(times):
   Q=(np.roll(P,1,1)+np.roll(P,-1,1)+np.roll(P,1,0)+np.roll(P,-1,0))*.25
   for i in range(1,len(P)-1):
    for j in range(0 if wrap else 1,P.shape[1] if wrap else P.shape[1]-1):
     P[i,j]=project(.28*P[i,j]+.72*Q[i,j])
  return P
 # Ear shells follow transverse sections, with a quad grid across the rounded apex.
 def section(t):
  cen=axis*t+across*np.interp(t,[.34,.40,.44],[-.049,-.059,-.064])+back*np.interp(t,[.34,.40,.44],[.018,.006,-.008])
  return np.array([shoot(cen+.22*r,-r) for r,h in strip07])
 strip07=[(across*np.cos(a)+back*np.sin(a),None) for a in np.arange(48)*np.pi/24]
 earstart=len(vertices)
 first=groups['Ear base'][:48]
 top=section(.348)
 shell=np.array([root[:48]]+[[project(q) for q in (1-u)*root[:48]+u*top] for u in np.linspace(0,1,8)[1:-1]]+[section(t) for t in np.linspace(.348,.442,13)])
 if not np.isfinite(shell).all():raise ValueError('Ear cross section missed. Check profile.')
 relax(shell,12)
 row=first
 for line in shell[1:]:
  nxt=[put(q) for q in line];panels(row,nxt,True);row=nxt
 grid=np.zeros((13,13),int)
 perimeter=[(0,j) for j in range(12)]+[(j,12) for j in range(12)]+[(12,12-j) for j in range(12)]+[(12-j,0) for j in range(12)]
 for ij,i in zip(perimeter,row):grid[ij]=i
 P=np.array([[xyz(i) if i else shell[-1].mean(0) for i in line] for line in grid])
 for _ in range(100):P[1:-1,1:-1]=(P[:-2,1:-1]+P[2:,1:-1]+P[1:-1,:-2]+P[1:-1,2:])/4
 for i in range(1,12):
  for j in range(1,12):P[i,j]=shoot(P[i,j]+axis*.09,-axis)
 relax(P,7,False)
 for i in range(1,12):
  for j in range(1,12):grid[i,j]=put(P[i,j])
 for a,b in zip(grid,grid[1:]):panels(a.tolist(),b.tolist())
 earend=len(vertices)
 # Fit the inner bowl only. Both perimeter crests, cap, back and attachment are immutable.
 # This domain is calibrated to this exact 19 x 48 shell.
 def contour(P):
  # Work in transverse ear sections, following the outside from one rim to the other.
  result=P.copy()
  for i in range(3,18):
   r=P[i]
   # Fixed crests are the endpoints. Sample the convex rear arc between them.
   back=r[np.arange(28,-3,-1)%48,:2]
   tangent=np.gradient(back,axis=0)
   norm=tangent[:,::-1]*np.array([-1,1])
   norm/=np.linalg.norm(norm,axis=1)[:,None]
   gap=np.interp(i,[3,7,12,17],[.021,.015,.013,.011])
   core=back+norm*gap
   track=np.vstack([r[31,:2],core,r[44,:2]])
   for _ in range(3):track[1:-1]=.5*track[1:-1]+.25*(track[2:]+track[:-2])
   d=np.r_[0,np.linalg.norm(np.diff(track,axis=0),axis=1).cumsum()]
   u=np.arange(1,13)/13
   u=u-.022*np.sin(2*np.pi*u)
   sample=np.array([np.interp(u*d[-1],d,c) for c in track.T]).T
   w=np.interp(i,[2,3,4,5,6,7,8,12,13,14,15,16,17,18],[0,.47,.77,.92,.98,1,1,1,.98,.94,.85,.65,.34,0])
   result[i,32:44,:2]=r[32:44,:2]*(1-w)+w*sample
   result[i,32:44,2]=(1-w)*r[32:44,2]+w*((1-u)*r[31,2]+u*r[44,2])
  for _ in range(5):
   a=result[3:18,32:44]
   a[:]=a*.6+.15*(result[2:17,32:44]+result[4:19,32:44])+.05*(result[3:18,31:43]+result[3:18,33:45])
  return result



 axes07=np.column_stack((across,-back,axis))
 fixed=np.array([xyz(i) for i in range(earstart,earstart+19*48)]).reshape(19,48,3)
 inner=contour(fixed@axes07)@axes07.T
 bowl_ids=[]
 for row07 in range(3,18):
  for col07 in range(32,44):
   idx=earstart+48*row07+col07
   x,y,z=inner[row07,col07]
   vertices[idx]=(float(x),float(-z),float(y))
   bowl_ids.append(idx)
 groups['Ear shell']=list(range(earstart,earend))
 groups['Ear shell mirrored']=[mirror(i) for i in groups['Ear shell']]
 groups['Inner ear only']=bowl_ids+[mirror(i) for i in bowl_ids]
 # Follow the existing front boundary from the glabella to the rear jaw.
 edges={(i,j) for f0 in faces[:oldcount] for i,j in zip(f0,f0[1:]+f0[:1])}
 walk={b:a for a,b in edges if (b,a) not in edges}
 path=[groups['Midface'][0]]
 while path[-1]!=2456 and len(path)<64:path.append(walk[path[-1]])
 assert len(path)==46,path
 scalpstart=len(vertices)
 rear=[2456]
 for a in np.linspace(0,np.pi/2,21)[1:]:
  q=shoot([.38*np.cos(a),.001,-.024-.38*np.sin(a)],[-np.cos(a),0,np.sin(a)])
  if a==np.pi/2:q[0]=0
  rear.append(put(q))
 arc=[]
 for a in np.linspace(-.72,3.395,32)[1:-1]:
  direction=[0,np.sin(a),-np.cos(a)]
  q=shoot(np.array([0,.133,-.012])+.45*np.array(direction),-np.array(direction))
  q[0]=0;arc.append(put(q))
 outer=path+rear[1:]+arc
 assert len(outer)==96
 outer=outer[34:]+outer[:34]
 base=groups['Ear base'][-48:]
 A=np.array([xyz(i) for i in base]);B=np.array([xyz(i) for i in outer])
 A2=np.empty_like(B);A2[::2]=A;A2[1::2]=(A+np.roll(A,-1,0))/2
 P=np.array([A2]+[[project(q) for q in (1-u)*A2+u*B] for u in np.linspace(0,1,19)[1:-1]]+[B])
 relax(P,86)
 row=base
 for line in P[1:7,::2]:
  nxt=[put(q) for q in line];panels(row,nxt,True);row=nxt
 P[7,2::4]=P[7,2::4]*.48+P[8,2::4]*.52
 nxt=[put(q) for q in P[7]]
 for j in range(0,48,2):
  a,b,c=[row[k%48] for k in range(j,j+3)]
  g,h,i,k,l=[nxt[n%96] for n in range(j*2,j*2+5)]
  faces.extend([(a,b,h,g),(b,k,i,h),(b,c,l,k)])
 row=nxt
 for line in P[8:-1]:
  nxt=[put(q) for q in line];panels(row,nxt,True);row=nxt
 panels(row,outer,True)
 neckstart=len(vertices)
 # Correct folds on the scalp using signed projected corner areas.

 scalpfaces=np.array([f for f in faces if max(f)>=scalpstart and max(f)<neckstart])
 p=np.array([xyz(j) for j in range(neckstart)])
 i,j,k=(np.roll(scalpfaces,m,axis=1).flatten() for m in [0,-1,1])
 center_s=np.array([0,.132,-.012])
 ref=p[i]-center_s;ref/=np.linalg.norm(ref,axis=1)[:,None]
 def signed():
  return (np.cross(p[j]-p[i],p[k]-p[i])*ref).sum(1)
 # Run only where the radial Jacobian is small. Preserve the outer borders.
 if np.median(signed())<0:ref*=-1
 free=np.arange(scalpstart,neckstart)
 free=free[~np.isin(free,rear)]
 seam=free[p[free,0]<1e-7]
# Improve spacing through the crown and center forehead before correcting signed areas.
 for step in range(72):
  D=p[j]-p[i]
  weight=np.clip(np.linalg.norm(D,axis=1),.002,.024)**.88
  sumw=np.bincount(i,weight,minlength=len(p))
  delta=np.zeros_like(p)
  np.add.at(delta,i,D*weight[:,None])
  p[free]+=.4*delta[free]/sumw[free,None]
  p[seam]=np.array([xyz(i) for i in seam])
  if step%4==3:
   for l in np.setdiff1d(free,seam):p[l]=project(p[l])
  p[seam,0]=0

 for it in range(170):
  U=p[j]-p[i];W=p[k]-p[i]
  score=signed()
  bad=score<.000022
  if not bad.any():break
  u=U[bad];w=W[bad];r=ref[bad]
  b=np.cross(w,r);c=np.cross(r,u);a=-b-c
  amount=(.000022-score[bad])/np.maximum((a*a+b*b+c*c).sum(1),1e-9)
  dp=np.zeros_like(p)
  for idx,diff in [(i,a),(j,b),(k,c)]:np.add.at(dp,idx[bad],amount[:,None]*diff)
  p[free]+=.31*dp[free]
  if it%6==5 or it==169:
   for l in free[np.linalg.norm(dp[free],axis=1)>0]:p[l]=project(p[l])
  p[seam,0]=0
 print('Scalp corners',np.sum(signed()<=0),signed().min())
 for l in free:
  x,y,z=p[l];vertices[l]=(float(x),float(-z),float(y))


 groups['Scalp']=list(range(scalpstart,len(vertices)))
 # Neck and submental transition. Pin both sagittal seams.
 neckstart=len(vertices)
 row=list(range(2474,2456,-1))+rear
 neckrows=[row]
 jaw=np.array([xyz(i) for i in row])
 def neckline(y):
  a=np.linspace(0,np.pi,len(row))
  return np.array([shoot([.35*np.sin(t),y,-.039+.35*np.cos(t)],[-np.sin(t),0,-np.cos(t)]) for t in a])
 target=neckline(-.158)
 P=np.array([jaw]+[[project(q) for q in (1-u)*jaw+u*target] for u in np.linspace(0,1,14)[1:-1]]+[neckline(y) for y in np.linspace(-.158,-.245,9)])
 P[:,:,0]=np.abs(P[:,:,0]);P[:,[0,-1],0]=0
 relax(P,20,False)
 for line in P[1:]:
  nxt=[put(q) for q in line];panels(row,nxt);row=nxt;neckrows.append(row)
 groups['Neck']=list(range(neckstart,len(vertices)))
 for name in ['Scalp','Neck']:
  groups[name]+= [mirror(i) for i in groups[name] if mirror(i)!=i]
 faces.extend([tuple(mirror(i) for i in reversed(f0)) for f0 in faces[oldcount:]])
 # Orient consistently by shared edge traversal.
 links=defaultdict(list)
 for j,f0 in enumerate(faces):
  for a,b in zip(f0,f0[1:]+f0[:1]):links[min(a,b),max(a,b)].append((j,a<b))
 assert max(map(len,links.values()))==2
 pending=[0];flip={0:False}
 while pending:
  j=pending.pop();f0=faces[j]
  for a,b in zip(f0,f0[1:]+f0[:1]):
   for k,side in links[min(a,b),max(a,b)]:
    rev=flip[j]^(side==(a<b))
    if k==j:continue
    if k not in flip:flip[k]=rev;pending.append(k)
    assert flip[k]==rev
 assert len(flip)==len(faces),(len(flip),len(faces))
 faces=[tuple(reversed(q)) if flip[j] else q for j,q in enumerate(faces)]
 print('regions',earstart,earend,scalpstart,neckstart,len(vertices))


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
  rim=rotate(np.array([xyz(i) for i in groups['Ear shell']]),np.radians(degrees))
  for sign,suffix in [(1,''),(-1,' mirrored')]:
   for region,points in [('Ear base',bent),('Ear shell',rim)]:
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
def eyelids(label,degree,lower=.315,one=False,brow=0):
 p=wrap_lids(E,degree,lower)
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
 pose('Mouth interior',label,cavity(p[0],opening)[0])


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




# Extend each expression to the attached rows with fixed eye and lip boundaries.
neighbors={}
for face in faces[startfaces:oldcount]:
 for a,b in zip(face,face[1:]+face[:1]):
  neighbors.setdefault(a,set()).add(b);neighbors.setdefault(b,set()).add(a)
ids=np.array(groups['Midface'])
adj=np.array([list(neighbors[i])+[i]*(6-len(neighbors[i])) for i in ids])
basecoords=np.array(vertices)
for k in obj.data.shape_keys.key_blocks:
 if k.name=='Basis' or k.name.startswith('Test'):continue
 shift=np.array([tuple(v.co) for v in k.data])-basecoords
 for _ in range(55):shift[ids]=shift[adj].mean(1)
 for i in ids:k.data[int(i)].co=basecoords[i]+shift[i]

def analyze(V,F):
 from mathutils.bvhtree import BVHTree
 report={}
 for label,target in V.items():
  pass
  eye=label in ['Blink','Half blink','Wink','Wide eyes','Brow lift','Squint']
  start,n=(0,48) if eye else (1152,56)
  f=F[(F.min(1)>=start)&(F.max(1)<start+(12*n if eye else 18*n+(333 if bridge is not None else 0)))]-start
  base=V['Basis'][start:start+(12*n if eye else 18*n+(333 if bridge is not None else 0))]
  f=F
  base=V['Basis']
  def props(v):
   t=v[f];a,b,c,d=t.transpose(1,0,2)
   return np.cross(c-a,d-b),np.linalg.norm(np.roll(t,1,axis=1)-t,axis=2)
  ref,l0=props(base)
  rows=[]
  for t in [0,.25,.5,.75,1]:
   v=base*(1-t)+target*t
   if label in ['Blink','Wink']:
    extra=V['Half blink']-.5*(base+V['Blink'])
    if label=='Wink':extra[576:]=0
    v+=4*t*(1-t)*extra
   normals,length=props(v)
   surface=BVHTree.FromPolygons(v.tolist(),f.tolist())
   pairs=[(i,j) for i,j in surface.overlap(surface) if i<j and not set(f[i])&set(f[j])]
   interior=0
   if pairs:
    cells=v[f];mid=cells.mean(1,keepdims=True)
    inset=BVHTree.FromPolygons((mid+(cells-mid)*.999).reshape(-1,3).tolist(),np.arange(len(f)*4).reshape(-1,4).tolist())
    interior=sum(1 for i,j in inset.overlap(inset) if i<j and not set(f[i])&set(f[j]))
   ring=v[start+2*n:start+3*n]
   top=np.arange(1,24) if eye else np.arange(-13,14)%56
   bot=(-top)%n if eye else (28-top)%n
   gap=np.linalg.norm(ring[top]-ring[bot],axis=1)
   flips=np.where(np.sum(normals*ref,axis=1)<=0)[0]
   rows.append(dict(value=t,interior_hits=interior,flipped=len(flips),overlap_candidates=len(pairs),min_ratio=float((length/l0).min()),max_ratio=float((length/l0).max()),max_gap=float(gap.max()),area_ratio=float(np.linalg.norm(normals,axis=1).sum()/np.linalg.norm(ref,axis=1).sum())))
  print(label,'flip',max(r['flipped'] for r in rows),'overlap',[r['overlap_candidates'] for r in rows],'ratio',round(rows[-1]['min_ratio'],2),round(rows[-1]['max_ratio'],2),'gap',round(rows[-1]['max_gap'],6),'pairs',pairs[:3],flips[:6])
  report[label]=rows
 return report
# Record near-contact candidates separately from intersections of slightly inset quads.


if bridge is not None:
 follow=np.array(groups['Neck']+groups['Scalp'])
 graph=defaultdict(set)
 for poly in faces[oldcount:]:
  for i,j in zip(poly,poly[1:]+poly[:1]):graph[i].add(j);graph[j].add(i)
 moving=np.array([i for i in follow if xyz(i)[1]>-.244])
 degree=max(len(graph[i]) for i in moving)
 near=np.array([list(graph[i])+[i]*(degree-len(graph[i])) for i in moving])
 for key in obj.data.shape_keys.key_blocks:
  if key.name=='Basis' or key.name.startswith('Test'):continue
  delta=np.array([tuple(v.co) for v in key.data])-basecoords
  for _ in range(130):delta[moving]=delta[near].mean(1)
  for i in moving:key.data[int(i)].co=basecoords[i]+delta[i]
 turns={'Neck turn 24':(24,0,0),'Neck turn -24':(-24,0,0),'Neck nod 12':(0,12,0),'Neck look up':(0,-12,0),'Neck side 12':(0,0,12),'Neck side -12':(0,0,-12),'Neck combined':(20,9,-7)}

 # Ramp down the neck by distance along the actual columns, including under the jaw.
 travel=np.zeros(len(vertices))
 Q=np.array([[xyz(i) for i in line] for line in neckrows])
 dist=np.linalg.norm(np.diff(Q,axis=0),axis=2).cumsum(0)
 dist=dist/dist[-1]
 for line,values in zip(neckrows[1:],dist):
  for i,u07 in zip(line,values):travel[i]=travel[mirror(i)]=u07
 def swivel(points,label):
  # Estimated occipital, upper cervical and lower neck centers in the calibrated bust frame.
  yaw,pitch,roll=turns[label]
  t=travel if len(points)==len(vertices) else np.zeros(len(points))
  q=points.copy()
  for origin,amounts,limit in [
   ([0,.003,-.065],[0,pitch*.82,roll*.18],.53),
   ([0,-.037,-.061],[yaw*.58,0,roll*.18],.69),
   ([0,-.107,-.054],[yaw*.42,pitch*.18,roll*.64],1.)]:
   u=np.clip(1-t/limit,0,1)
   q-=origin
   for deg,axis07 in zip(amounts,np.eye(3)[[1,0,2]]):
    if not deg:continue
    a=np.radians(deg)*u*u*(3-2*u)
    q=q*np.cos(a[:,None])+np.cross(axis07,q)*np.sin(a[:,None])+np.outer(q@axis07,axis07)*(1-np.cos(a[:,None]))
   q+=origin
  return q
 for label in turns:
  key=obj.shape_key_add(name=label,from_mix=False)
  for pt,(x,y,z) in zip(key.data,swivel(basecoords[:,[0,2,1]]*[1,1,-1],label)):pt.co=(x,-z,y)

V={k.name:np.array([(v.co.x,v.co.z,-v.co.y) for v in k.data]) for k in obj.data.shape_keys.key_blocks}
np.savez_compressed(out/'cage.npz',faces=np.array(faces),**V)
isolation={}
for label,arr in V.items():
 if label.startswith('Test'):allowed=['Ear shell','Ear shell mirrored','Ear base','Ear base mirrored']
 elif label in ['Half blink','Blink','Squint','Wide eyes','Brow lift','Wink']:allowed=['Eyelid'] if label=='Wink' else ['Eyelid','Eyelid mirrored']
 else:allowed=['Lips','Cheeks and chin','Mouth interior']
 if not label.startswith('Test'):allowed=allowed+['Midface']
 if label.startswith('Neck '):allowed=[n for n in groups if n!='Neck']+['Neck']
 allowed+=['Scalp','Neck']
 mask=np.ones(len(arr),bool)
 for name in allowed:mask[groups.get(name,[])]=False
 if label.startswith('Neck '):mask=V['Basis'][:,1]<-.24499
 drift=float(np.abs(arr[mask]-V['Basis'][mask]).max())
 isolation[label]=drift
 if drift>1e-7:raise ValueError('Unexpected movement: '+label)
(out/'isolation.json').write_text(json.dumps(isolation,indent=2))
report=analyze(V,np.array(faces))
(out/'motion-tests.json').write_text(json.dumps(report,indent=2))
for block in obj.data.shape_keys.key_blocks:block.value=0.0
# Inferred stylized dentition and tongue. Keep them separate from the retopology cage.
def rounded(dims,exponent):
 points=[];quads=[];lookup={}
 for axis_id in range(3):
  i=(axis_id+1)%3;j=(axis_id+2)%3
  for side in [0,dims[axis_id]]:
   def index(x,y):
    t=[0,0,0];t[axis_id]=side;t[i]=x;t[j]=y;k=tuple(t)
    if k not in lookup:
     a=2*np.array(t)/dims-1
     a=a/np.linalg.norm(a)
     lookup[k]=len(points);points.append(np.sign(a)*np.abs(a)**exponent)
    return lookup[k]
   for x in range(dims[i]):
    for y in range(dims[j]):
     q=[index(x,y),index(x+1,y),index(x+1,y+1),index(x,y+1)]
     quads.append(q if side else q[::-1])
 return np.array(points),np.array(quads)
def arch_point(t,side,lower):
 # Continuous dental arch measured relative to the inner lip frame.
 u=np.abs(t)
 stations=np.array([[0,0,-8],[1,11,-8.9],[2,20,-11.8],[3,27,-17],[4,32,-24.8],[5,35,-33],[6,37.5,-43.3],[7,39,-54.5]])*.001
 def eval_at(k):
  x=np.interp(np.abs(k),np.arange(8),stations[:,1])*np.sign(k)
  z=np.interp(np.abs(k),np.arange(8),stations[:,2])
  return np.c_[x,z]
 a=eval_at(t);dx,dz=(eval_at(t+.25)-eval_at(t-.25)).T
 a+=np.c_[-dz,dx]*(side/np.hypot(dx,dz))[:,None]
 if lower:a[:,1]-=.0045;a[:,0]*=.931
 return a.T
def inside_parts():
 for arch in [1,-1]:
  P=[];F=[]
  for i in range(-7,7):
   index=int(abs(i+.5))
   p,f=rounded([4,4,4],.46)
   t=i+.5+.476*p[:,0]
   thick=[.0026,.0028,.0031,.0035,.0036,.004,.004][index]
   x,z=arch_point(t,thick*p[:,2]*(1+.18*p[:,1]*arch),arch<0)
   tip=[-.0025,-.001,-.0023,-.001,-.0007,-.0004,-.0003][index] if arch==1 else [-.0014,-.0015,-.0038,-.0026,-.0025,-.0023,-.0023][index]
   y=tip+(arch*(.013-.003*(index>=5))-tip)*(.5+.5*p[:,1]*arch)
   if index==2:y-=arch*.0015*(1-np.abs(p[:,0]))*(1-p[:,1]*arch)/2
   F.extend(f+len(P));P.extend(np.c_[x,y,z])
  yield ('Upper teeth' if arch==1 else 'Lower teeth'),np.array(P),np.array(F)
 for arch in [1,-1]:
  p,f=rounded([44,4,4],.75)
  x,z=arch_point(p[:,0]*6.98,.0043*p[:,2]-.0018,arch<0)
  y=arch*(.0124-.0023*np.abs(p[:,0])**4+.002*p[:,1])
  yield ('Upper gums' if arch==1 else 'Lower gums'),np.c_[x,y,z],f
 p,f=rounded([10,4,14],.86)
 x,y,z=p.T
 yield 'Tongue',np.c_[.018*x*(1-.28*z),-.009+.0032*y+.0015*z+.001*x*x,-.038+.018*z],f

extra={}
for name,P,F in inside_parts():
 part=bpy.data.meshes.new(name)
 local=cen+P*unitmouth
 part.from_pydata(local[:,[0,2,1]]*[1,-1,1],[],F.tolist());part.update()
 for poly in part.polygons:poly.use_smooth=True
 piece=bpy.data.objects.new(name,part);bpy.context.collection.objects.link(piece)
 piece.scale=obj.scale;piece.location=obj.location
 mat=bpy.data.materials.new(name);mat.diffuse_color=(.52,.13,.17,1) if name=='Tongue' or 'gums' in name else (.96,.86,.70,1)
 part.materials.append(mat)
 extra[name]=(piece,local,F)

 piece.shape_key_add(name='Basis',from_mix=False)
 for label,opening in [('Jaw open',.029),('Smile',.006),('Pucker',.005),('Speech O',.026),('Speech EE',.008)]:
  if name.startswith('Upper'):continue
  k=piece.shape_key_add(name=label,from_mix=False);k.value=0
  a=local.copy()
  if name.startswith('Lower'):
   # Rigid translation, independent of the lip funnel.
   a+=np.array([0,-.53,-.09])*opening
  else:
   u=(P[:,2]+.056)/.036
   a[:,1]-=opening*(.32+.13*u)
   if label=='Speech EE':a[:,1]+=.004*u**2
   if label=='Speech O':a[:,2]-=.002*u
  for pt,(x,y,z) in zip(k.data,a):pt.co=(x,-z,y)
  driver=k.driver_add('value').driver;driver.type='AVERAGE'
  var=driver.variables.new();var.name='pose';var.type='SINGLE_PROP'
  var.targets[0].id_type='KEY';var.targets[0].id=obj.data.shape_keys
  var.targets[0].data_path=obj.data.shape_keys.key_blocks[label].path_from_id('value')
 if bridge is not None:
  for label in turns:
   k=piece.shape_key_add(name=label,from_mix=False)
   for pt,(x,y,z) in zip(k.data,swivel(local,label)):pt.co=(x,-z,y)
   driver=k.driver_add('value').driver;driver.type='AVERAGE'
   var=driver.variables.new();var.name='pose';var.type='SINGLE_PROP'
   var.targets[0].id_type='KEY';var.targets[0].id=obj.data.shape_keys
   var.targets[0].data_path=obj.data.shape_keys.key_blocks[label].path_from_id('value')

# Check individual controls against the shell and neighbouring pieces.
def collision_check():
 results={};saved={}
 for label,delta in V.items():
  if label in ('Basis','Seal','Jaw open','Smile','Pucker','Frown','Speech O','Speech EE'):
   counts=[]
   for t in (0,.25,.5,.75,1):
    points=V['Basis']*(1-t)+delta*t
    solids=[BVHTree.FromPolygons(points.tolist(),cavity_faces,all_triangles=False)]
    count=0
    for name,(piece,P,F) in extra.items():
     keys=piece.data.shape_keys
     Q=P
     if keys and label in keys.key_blocks:
      target=np.array([(v.co.x,v.co.z,-v.co.y) for v in keys.key_blocks[label].data])
      Q=(1-t)*P+t*target
     tree2=BVHTree.FromPolygons(Q.tolist(),F.tolist())
     for ix,solid in enumerate(solids):
      if (name=='Upper gums' and ix==1) or (name=='Lower gums' and ix==2):continue
      hits=len(solid.overlap(tree2))
      if hits and t==1:print('check',label,name,ix,hits)
      count+=hits
     solids.append(tree2)
    counts.append(count)
   results[label]=counts
 return results
contacts=collision_check()
print('Oral contacts',contacts)
(out/'oral-clearance.json').write_text(json.dumps(contacts,indent=2))

obj.active_shape_key_index=0

warnings=[k+' oral contact' for k,c in contacts.items() if any(c)]
for label,stages in report.items():
 if any(r['interior_hits'] or r['flipped'] or r['max_ratio']>1.65 or r['min_ratio']<.45 for r in stages):
  warnings.append(label)
status='Inspect these poses: '+', '.join(warnings) if warnings else 'No threshold warnings. Visually check fit and contact.'
print(status)
(out/'Review.txt').write_text(status+'\nVisual fit is not scored. Inspect eyelid and lip alignment on the reference. See motion-tests.json.')
source.hide_set(True);source.hide_render=True
for name,sub in [('Nose',[i for i in ids if abs(vertices[i][0])<.035]),('Oral back',groups['Mouth interior'][336:])]:
 obj.vertex_groups.new(name=name).add([int(i) for i in sub],1,'REPLACE')
obj.show_in_front=False;obj.display_type='SOLID';obj.show_wire=True;obj.show_all_edges=True
# Independent spherical supports. Grayscale markers have no projecting geometry.
def eye_material(name,col):
 mat=bpy.data.materials.new(name);mat.diffuse_color=(*col,1)
 mat.use_nodes=True
 next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(*col,1)
 return mat
eye_mats=[eye_material('Sclera',(.84,.83,.8)),eye_material('Iris guide',(.15,.21,.22)),eye_material('Pupil guide',(.012,.015,.017))]
c,r,w=orbit
for sign,side in [(1,'L'),(-1,'R')]:
 globe=np.array([sign*c[0],c[1],c[2]])
 bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=80,radius=float(r))
 eye=bpy.context.object;eye.name='Eye.'+side
 eye.location=center+unit*globe[[0,2,1]]*[1,-1,1];eye.scale=(unit,)*3
 # Put poles on the optical axis. The support is rotation invariant.
 # Set the painted guide pole by the aperture, independent of the spherical support.
 aim=(E[2,12]+E[2,36])/2-c
 rot=Vector((0,-1,0)).rotation_difference(Vector((sign*aim[0],-aim[2],aim[1])))
 for v in eye.data.vertices:v.co=(v.co.x,-v.co.z,v.co.y)
 eye.data.update()
 for mat in eye_mats:eye.data.materials.append(mat)
 for poly in eye.data.polygons:
  poly.use_smooth=True
  a=-poly.center.y/r
  poly.material_index=2 if a>np.cos(.115) else 1 if a>np.cos(.30) else 0
 for v in eye.data.vertices:v.co=rot@v.co
 eye.data.update()
 eye['support_radius']=float(r)
 eye['guide']='Neutral markers. Rotate about local Z and X to check gaze.'
 if not cfg.get('face_only',False):
  eye.shape_key_add(name='Basis',from_mix=False)
  P=np.array([tuple(v.co) for v in eye.data.vertices])[:,[0,2,1]]*[1,1,-1]+globe
  for label in turns:
   block=eye.shape_key_add(name=label,from_mix=False)
   for pt,(x,y,z) in zip(block.data,swivel(P,label)-globe):pt.co=(x,-z,y)
   drv=block.driver_add('value').driver
   var=drv.variables.new();var.name='turn';var.targets[0].id_type='KEY';var.targets[0].id=obj.data.shape_keys
   var.targets[0].data_path=obj.data.shape_keys.key_blocks[label].path_from_id('value');drv.expression='turn'
for p in obj.data.polygons:p.use_smooth=True
obj.show_wire=False;obj.show_all_edges=False
(out/'support.json').write_text(json.dumps(dict(center=c.tolist(),radius=float(r),width=float(w))))
# Restore the midpoint curvature during continuous interpolation.
for label in ['Blink','Wink']:
 block=obj.shape_key_add(name=label+' arc',from_mix=False)
 offset=V['Half blink']-(V['Basis']+V['Blink'])*.5
 if label=='Wink':offset[576:]=0
 for pt,(x,y,z) in zip(block.data,V['Basis']+offset):pt.co=(x,-z,y)
 drv=block.driver_add('value').driver
 var=drv.variables.new();var.name='amount';var.targets[0].id_type='KEY';var.targets[0].id=obj.data.shape_keys
 var.targets[0].data_path=obj.data.shape_keys.key_blocks[label].path_from_id('value');drv.expression='4*amount*(1-amount)'


def check_eyes():
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 rows=[];views={}
 keys=obj.data.shape_keys.key_blocks
 F=np.array(faces)
 skin=F[~np.any((F<1152)&(F%576<48),axis=1)]
 def points(o):
  m=obj.matrix_world.inverted()@o.matrix_world
  return np.array([tuple(m@v.co) for v in o.data.vertices])[:,[0,2,1]]*[1,1,-1]
 for label in ['Blink','Wink','Squint','Wide eyes','Brow lift','Half blink']:
  for t in ([0,.125,.25,.375,.5,.625,.75,.875,1,.75,.5,.25,0] if label in ['Blink','Wink'] else [.5,1]):
   keys[label].value=t;bpy.context.view_layer.update()
   graph=bpy.context.evaluated_depsgraph_get()
   pts=points(obj.evaluated_get(graph))
   if label=='Blink':views[str(float(t))]=pts
   bvh=BVHTree.FromPolygons(pts.tolist(),skin.tolist())
   for i,side in enumerate('LR'):
    globe=bpy.data.objects['Eye.'+side].evaluated_get(graph)
    P=points(globe);C=P.mean(0);R=np.linalg.norm(P-C,axis=1).max()
    if not rows or side not in views:
     views[side]=P;views[side+'f']=np.array([list(tr.vertices) for tr in globe.data.loop_triangles]);views[side+'m']=np.array([tr.material_index for tr in globe.data.loop_triangles])
    margin=bvh.find_nearest(Vector(C))[3]-R
    E=pts[i*576:(i+1)*576].reshape(12,48,3)
    overlap=R-np.max(np.linalg.norm(E[0]-C,axis=1))
    gap=np.linalg.norm(E[2,1:24]-E[2,47:24:-1],axis=1).max()
    ok=margin>0 and overlap>R*.002 and (gap<1e-6 if t==1 and (label=='Blink' or label=='Wink' and i==0) else True)
    rows.append(dict(side=side,pose=label,t=t,clearance=float(margin),buried=float(overlap),opening=float(gap),ok=bool(ok)))
  keys[label].value=0
 bpy.context.view_layer.update()
 (out/'eye-clearance.json').write_text(json.dumps(rows,indent=2))
 np.savez(out/'views.npz',faces=F,**views)
 print('Eye samples',len(rows),'failures',sum(not row['ok'] for row in rows))
 if not all(row['ok'] for row in rows):
  with (out/'Review.txt').open('a') as file:file.write('\nSTOP. Eye clearance failed. Refit before UVs.')
check_eyes()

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
obj["eye_fit_status"]="Fitted spherical eye study. Check clearance report and inspect before UVs."
(out/'Eye fitting.txt').write_text('Eye fitting belongs at the eyelid construction step, before UVs and paint. For each eye that moves, first fit the actual globe and corneal bulge or a character-specific convex eye surface using the approved references. If the fit is unknown, keep the lids provisional. This build uses a sphere without a separate cornea. Check eye-clearance.json and inspect the result before accepting it. Never infer a pass from closed edges alone.\nBuild both margins and their inward folds against that surface. Extend the inner wall behind the visible opening at both corners, maintain overlap through motion and leave the outer silhouette intact. Move the lids in arcs around the eye and carry their thickness with them. Inspect the actual interpolated blink, independent winks and gaze extremes. Check quarter steps, full closure and reopening, both corners, side, below and oblique views with lashes hidden and bright contrasting space behind the eye. Show cross sections and report any cornea penetration, open slit or view into the skull. Fix a bad globe fit at fitting, a short return at lid construction and a bad path at blink rigging. Repeat affected checks before unwrapping. For intentionally static or absent eyes, explain what applies.\n',encoding="utf-8")
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Feature loops.blend'))
print('SAVED',out,len(faces),'quads')








