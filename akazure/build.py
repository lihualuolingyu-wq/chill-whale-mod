from pathlib import Path
import os,runpy,sys
base=Path(sys.argv[1]); here=Path(__file__).resolve().parent
m=runpy.run_path(str(here/"mmd_tools"/"pmx.py"))["load"](sys.argv[2])
import numpy as np, UnityPy, ast,zlib,unicodedata
from pathlib import Path
from PIL import Image
from scipy.spatial.transform import Rotation
def objects(f):
 env=UnityPy.load(str(base/'game'/f));return env,{o.path_id:o for o in env.objects}
se,s=objects('sharedassets3.assets'); le,l=objects('level3')
def tree(d,k):return d[k].read_typetree()
def owner(d,t):return tree(d,t['m_GameObject']['m_PathID'])['m_Name']
rig=tree(l,10548);template=tree(s,535);face=tree(s,710)
bones=[owner(l,tree(l,b['m_PathID'])).removeprefix('Character_') for b in rig['m_Bones']]
bind=np.array([[[t[f'e{i}{j}'] for j in range(4)] for i in range(4)] for t in template['m_BindPose']])
dest=np.linalg.inv(bind)[:,:3,3]
mapping={'下半身':'Hips','上半身':'Spine','上半身2':'Spine2','頭':'Head','首':'Neck','腰':'Hips'}
for side,prefix in [('左','Left'),('右','Right')]:
 for jp,en in [('目','Eye'),('肩','Shoulder'),('腕','Arm'),('ひじ','ForeArm'),('手首','Hand'),('足','UpLeg'),('ひざ','Leg'),('足首','Foot'),('つま先','ToeBase'),('足先EX','Foot')]:
  mapping[side+jp]=prefix+en
 for jp,en in [('親指','Thumb'),('人指','Index'),('中指','Middle'),('薬指','Ring'),('小指','Pinky')]:
  for j in range(3):mapping[side+jp+str(j+(jp!='親指'))]=prefix+'Hand'+en+str(j+1)
names=[unicodedata.normalize('NFKC',b.name) for b in m.bones]
axis=np.array([-1,1,-1]);src=np.array([b.location for b in m.bones])*axis
direct={i:bones.index(mapping[n]) for i,n in enumerate(names) if n in mapping}
source={v:k for k,v in direct.items() if 'EX' not in names[k] and names[k]!='腰'}
scale=(dest[bones.index('Head'),1]-dest[bones.index('LeftFoot'),1])/(src[names.index('頭'),1]-src[names.index('左足首'),1])
def slot(i):
 while i>=0 and i not in direct:i=m.bones[i].parent
 return direct.get(i,bones.index('Hips'))
slots=[slot(i) for i in range(len(names))]
# Transform each weighted joint from the PMX rest pose into the game's rest pose.
P=np.array([v.co for v in m.vertices])*axis*scale
N=np.array([v.normal for v in m.vertices])*axis
W=np.zeros((len(P),len(bones)),np.float32)
for i,v in enumerate(m.vertices):
 b=v.weight
 if b.type==0:weights=[1.]
 elif b.type in (1,3):
  a=b.weights[0] if b.type==1 else b.weights.weight;weights=[a,1-a]
 else:weights=b.weights
 for j,a in zip(b.bones,weights):
  if a>0:W[i,slots[j]]+=a
assert np.allclose(W.sum(1),1,atol=1e-4)
position=np.zeros_like(P);normal=np.zeros_like(N)
for target,j in source.items():
 idx=W[:,target]>0
 if not idx.any():continue
 R=np.eye(3)
 chain={'Shoulder':'Arm','Arm':'ForeArm','ForeArm':'Hand','Hand':'HandMiddle1','UpLeg':'Leg','Leg':'Foot'}
 name=bones[target]
 for side in ['Left','Right']:
  stem=name.removeprefix(side)
  child=side+chain.get(stem,'') if stem in chain else (name[:-1]+str(int(name[-1])+1) if name.startswith(side+'Hand') and name[-1] in '12' else '')
  if name.startswith(side) and child in bones and bones.index(child) in source:
   k=bones.index(child);a=src[source[k]]-src[j];b=dest[k]-dest[target];a/=np.linalg.norm(a);b/=np.linalg.norm(b);cross=np.cross(a,b)
   if np.linalg.norm(cross)>1e-8:R=Rotation.from_rotvec(cross/np.linalg.norm(cross)*np.arctan2(np.linalg.norm(cross),a@b)).as_matrix()
   break
 weight=W[idx,target,None];position[idx]+=weight*((P[idx]-src[j]*scale)@R.T+dest[target]);normal[idx]+=weight*(N[idx]@R.T)
assert all(k in source for k in np.flatnonzero(W.sum(0)))

# Fit one continuous rest-pose deformation across skin, sleeves and finger seams.
# Keep head-space details, especially the iris and sclera, together.
from scipy.interpolate import RBFInterpolator
original_position = position.copy()
head = bones.index('Head')
head_shift = dest[head] - src[source[head]]*scale
for name in ('LeftEye','RightEye'):
    eye = bones.index(name)
    W[:,head] += W[:,eye]
    W[:,eye] = 0
# Enforce the same reference frame for iris, eye whites, brows and eyelids.
offset=0
for material in m.materials:
    count=material.vertex_count//3
    if material.name in ('DS_M_eyes','DS_M_whiteEye','DS_M_head','DS_M_eyebrows','DS_M_Mouth'):
        ids=np.unique(np.asarray(m.faces[offset:offset+count]))
        W[ids]=0
        W[ids,head]=1
    offset+=count
head_only = W[:,head] > 0.999
position[head_only] = P[head_only] + head_shift
normal[head_only] = N[head_only]
for side, sign in [('Left', -1), ('Right', 1)]:
    limb = [k for k in source if bones[k].startswith(side) and any(word in bones[k] for word in ('Shoulder','Arm','Hand'))]
    landmarks = [source[k] for k in limb]
    origin = src[landmarks]*scale
    target = dest[limb]
    # Attach the inner shoulder to the neck and upper chest.
    for k in [bones.index('Neck'),bones.index('Spine2')]:
        origin=np.vstack([origin,src[source[k]]*scale])
        target=np.vstack([target,dest[k]])
    warp=RBFInterpolator(origin,target-origin,kernel='thin_plate_spline',smoothing=1e-8)
    mass=W[:,limb].sum(1)
    arm=mass>0
    # Include adjacent chest geometry so shared shoulder edges stay together.
    q=P[:,0]*sign
    upper=(q>0.018)&(P[:,1]>1.25)&(P[:,1]<1.49)&(W[:,bones.index('Spine2')]>0.01)
    mask=arm|upper
    alpha=np.maximum(np.clip(mass*3,0,1), np.where(upper,np.clip((q-0.018)/0.065,0,1),0))[mask,None]
    rest=P[mask];position[mask]=(1-alpha)*position[mask]+alpha*(rest+warp(rest))
    # Transform shading normals with the inverse-transpose local Jacobian.
    jac=np.stack([(warp(rest+e)-warp(rest-e))/0.0002 for e in np.eye(3)*0.0001],axis=2)+np.eye(3)
    adjusted=np.linalg.solve(jac.transpose(0,2,1),N[mask,:,None])[:,:,0]
    normal[mask]=(1-alpha)*normal[mask]+alpha*adjusted
    print(side,'joint max error (mm)',np.linalg.norm(origin+warp(origin)-target,axis=1).max()*1000)
assert np.isfinite(position).all() and np.isfinite(normal).all()
# Preserve radial dimensions while fitting phalanges to the game's joint spacing.
def unit(v):
    return v/np.linalg.norm(v)
def frame(axis, across):
    u=unit(axis); n=unit(np.cross(u,across))
    return np.stack((u,np.cross(n,u),n),axis=1)
def ease(q):
    q=np.clip(q,0,1)
    return q*q*(3-2*q)
offset=0
bodyparts=np.zeros(len(P),bool)
for mat in m.materials:
    count=mat.vertex_count//3
    if mat.name in ('DS_M_Body','DS_M_Upper','DS_M_Apron','DS_M_Sleeve','DS_M_Accssory','DS_M_bodyTransparent'):
        bodyparts[np.unique(np.asarray(m.faces[offset:offset+count]))]=True
    offset+=count
previous=position.copy()
for side,sign in [('Left',-1),('Right',1)]:
    wrist=bones.index(side+'Hand')
    def srcpt(k):return src[source[k]]*scale
    i1=bones.index(side+'HandIndex1'); p1=bones.index(side+'HandPinky1'); middle=bones.index(side+'HandMiddle1')
    across0=srcpt(i1)-srcpt(p1);across1=dest[i1]-dest[p1]
    accum=np.zeros_like(P);nsum=np.zeros_like(P);mass=np.zeros(len(P))
    for k in [wrist]+[i for i in source if bones[i].startswith(side+'Hand') and bones[i][-1].isdigit()]:
        mask=W[:,k]>0
        if not mask.any():continue
        name=bones[k]
        if k==wrist:child=middle
        else:child=bones.index(name[:-1]+str(int(name[-1])+1))
        delta1=dest[child]-dest[k]
        if child in source:delta0=srcpt(child)-srcpt(k)
        else:delta0=srcpt(k)-srcpt(bones.index(name[:-1]+'2'))
        f0=frame(delta0,across0);f1=frame(delta1,across1)
        local=(P[mask]-srcpt(k))@f0
        axial=np.linalg.norm(delta1)/np.linalg.norm(delta0) if child in source else 1
        local[:,0]*=axial
        weight=W[mask,k,None]
        accum[mask]+=weight*(local@f1.T+dest[k]);nsum[mask]+=weight*(N[mask]@f0@f1.T);mass[mask]+=weight[:,0]
    position=position*(1-mass[:,None])+accum
    normal=normal*(1-mass[:,None])+nsum
    # Use one smooth shoulder displacement across cloth, trim and exposed skin.
    shoulder=bones.index(side+'Shoulder'); arm=bones.index(side+'Arm')
    q=P[:,0]*sign
    region=ease((P[:,1]-1.19)/.10)*ease((1.57-P[:,1])/.09)*ease((.275-q)/.075)*ease((q+.01)/.035)*bodyparts
    chest=bones.index('Spine2')
    shoulder_t=ease((q-.018)/.09)
    displacement=(1-shoulder_t[:,None])*(dest[chest]-srcpt(chest))+shoulder_t[:,None]*(dest[arm]-srcpt(arm))
    position=position*(1-region[:,None])+(P+displacement)*region[:,None]
    normal=normal*(1-region[:,None])+N*region[:,None]
    # Give overlapping pieces the same clavicle and upper arm influence in the cap.
    cap=region*ease((q-.025)/.05)*ease((P[:,1]-1.27)/.075)
    arm_t=ease((q-.082)/.10)
    W*=1-cap[:,None];W[:,arm]+=cap*arm_t;W[:,shoulder]+=cap*(1-arm_t)
# Fit connected torso garments in one rest space. Isolate sleeve caps by
# proximity to the upper arm so that forward chest vertices follow the spine.
torso_slots=[bones.index(n) for n in ('Hips','Spine','Spine1','Spine2')]
hip,spine,mid,chest=torso_slots
y=P[:,1]
center=np.abs(P[:,0])
part=np.zeros(len(P),bool)
off=0
for mat in m.materials:
    count=mat.vertex_count//3
    if mat.name in ('DS_M_Body','DS_M_bodyTransparent','DS_M_Upper','DS_M_Apron','DS_M_Skirt','DS_M_Accssory','DS_M_Sleeve'):
        part[np.unique(np.asarray(m.faces[off:off+count]))]=True
    off+=count
# Author's chest projects forwards of the shoulder sockets. Retain its
# cross section and use the same spatial weighting for the apron and the skin.
near_arm=np.zeros(len(P))
for side in ('Left','Right'):
    shoulder_src=src[source[bones.index(side+'Arm')]]*scale
    dist=np.linalg.norm(P-shoulder_src,axis=1)
    near_arm=np.maximum(near_arm,(1-ease((dist-.04)/.075))*ease((center-.055)/.055))
weight=part*ease((y-.91)/.14)*(1-ease((y-1.407)/.055))*(1-ease((center-.132)/.075))*(1-near_arm)
# Feather out on the back, where hair and ornaments cross the clothing.
weight*=ease((P[:,2]+.22)/.09)
spine_src=src[source[chest]]*scale
hip_src=src[source[hip]]*scale
mix=ease((y-hip_src[1]+.07)/.23)
shift=(1-mix[:,None])*(dest[hip]-hip_src)+mix[:,None]*(dest[chest]-spine_src)
position=(1-weight[:,None])*position+weight[:,None]*(P+shift)
normal=(1-weight[:,None])*normal+weight[:,None]*N
yy=(P+shift)[:,1]
knot=[dest[k,1] for k in torso_slots]
W*=1-weight[:,None]
for j,k in enumerate(torso_slots):
    a=ease((yy-knot[j-1])/(knot[j]-knot[j-1])) if j else 1.
    b=1-ease((yy-knot[j])/(knot[j+1]-knot[j])) if j<3 else 1.
    W[:,k]+=weight*a*b
assert np.allclose(W.sum(1),1,atol=.0001)

# Match cloth and skin in a common shoulder rest frame, with an arm transition
# along the upper arm instead of a separate transition for each garment.
off=0
ruffle=np.zeros(len(P),bool)
for mat in m.materials:
    count=mat.vertex_count//3
    if mat.name=='DS_M_Apron':ruffle[np.unique(np.asarray(m.faces[off:off+count]))]=True
    off+=count
for side,sign in [('Left',-1),('Right',1)]:
    arm=bones.index(side+'Arm');clav=bones.index(side+'Shoulder')
    a=srcpt(arm);e=srcpt(bones.index(side+'ForeArm'));direction=unit(e-a)
    along=(P-a)@direction
    lateral=P[:,0]*sign
    mask=part*ease((lateral-.036)/.04)*ease((P[:,1]-1.245)/.055)*ease((1.52-P[:,1])/.05)*ease((.235-lateral)/.045)
    mask*=(1-ease((P[:,2]-.025)/.06))*(1-ease((np.linalg.norm(P-a,axis=1)-.065)/.07))*ease((lateral-.065)/.035)
    arm_w=ease((along+.012)/.088)
    clav_w=(1-arm_w)*ease((lateral-.033)/.075)
    spine_w=1-arm_w-clav_w
    shift=spine_w[:,None]*(dest[chest]-srcpt(chest))+clav_w[:,None]*(dest[clav]-srcpt(clav))+arm_w[:,None]*(dest[arm]-a)
    # Increase clearance on the upper surface of the apron strap.
    lift=ruffle[:,None]*.006*unit(np.array([sign*.25,.9,.28]))
    position=(1-mask[:,None])*position+mask[:,None]*(P+shift+lift)
    normal=(1-mask[:,None])*normal+mask[:,None]*N
    W*=1-mask[:,None];W[:,chest]+=mask*spine_w;W[:,clav]+=mask*clav_w;W[:,arm]+=mask*arm_w

# Fit the ears and their bows as complete connected accessories.
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
T=np.array(m.faces);M=np.repeat([x.name for x in m.materials],[x.vertex_count//3 for x in m.materials])
def components(mat):
 tri=T[M==mat];v,ind=np.unique(np.round(P,5),axis=0,return_inverse=True);a=ind[tri];i=a.ravel();j=np.roll(a,-1,axis=1).ravel()
 n,labels=connected_components(coo_matrix((np.ones(len(i)),(i,j)),shape=(len(v),len(v))),directed=False)
 for k in np.unique(labels[i]):
  ix=np.unique(tri[labels[a[:,0]]==k]);yield ix

for ix in components('DS_M_Accssory'):
    c=P[ix].mean(0)
    if c[1]<1.49 or abs(c[0])<.07:continue
    sign=np.sign(c[0])
    pivot=src[names.index('ear.R.001' if sign>0 else 'ear.L.001')]*scale+head_shift
    rot=Rotation.from_euler('z',-sign*14,degrees=True).as_matrix()
    position[ix]=(P[ix]+head_shift-pivot)@rot.T+pivot+[-sign*.012,0,.004]
    normal[ix]=N[ix]@rot.T
    W[ix]=0;W[ix,head]=1

# Preserve the authored shoulder opening with a shared deformation of its layers.
# The outer sleeve follows the upper arm past the cap; the frill stays on the chest.
upper_region=part*ease((np.abs(P[:,0])-.025)/.044)*ease((.275-np.abs(P[:,0]))/.060)*ease((P[:,1]-1.19)/.080)*ease((1.49-P[:,1])/.035)
upper_region*=1-ease((P[:,2]-.016)/.065)
for side,sign in [('Left',-1),('Right',1)]:
    arm=bones.index(side+'Arm');clav=bones.index(side+'Shoulder')
    a=srcpt(arm);q=P[:,0]*sign;region=upper_region*(q>0)
    h=ease((P[:,1]-1.19)/.19)
    sidew=ease((q-.07)/.10)
    upper_w=ease((q-.115)/.09)
    clav_w=(1-upper_w)*sidew*.65
    back_w=1-upper_w-clav_w
    # Keep a single translation across the shoulder joint and all nearby layers.
    delta=(1-h[:,None])*(dest[chest]-srcpt(chest))+h[:,None]*(dest[arm]-a)
    position=(1-region[:,None])*position+region[:,None]*(P+delta)
    normal=(1-region[:,None])*normal+region[:,None]*N
    W*=1-region[:,None];W[:,chest]+=region*back_w;W[:,clav]+=region*clav_w;W[:,arm]+=region*upper_w
fit=np.load(here/'shoulders.npz');ii=fit['ids'];position[ii]=P[ii]+fit['delta'];W[ii]=fit['weights'];normal[ii]=normal[ii]*(1-fit['alpha'])+N[ii]*fit['alpha']
# Compare mid-shaft cross sections in the source and both fitted meshes.
def section(pts,ids):
    vals=np.linalg.svd(pts[ids]-pts[ids].mean(0),compute_uv=False)
    return vals[-1]
measures=[[],[]]
for k in source:
    if 'Hand' not in bones[k] or not bones[k][-1].isdigit():continue
    chosen=(W[:,k]>.94)&bodyparts
    if chosen.sum()<10:continue
    ref=section(P,chosen)
    if ref<1e-6:continue
    for j,mesh in enumerate((previous,position)):measures[j].append(section(mesh,chosen)/ref)
print('finger region thickness ratio p10,median, n:',[(np.percentile(a,[10,50]),len(a)) for a in measures])
assert np.isfinite(position).all() and np.allclose(W.sum(1),1,atol=.0001)

# Duplicate texture seams and map each source texture into its atlas tile.
uv=np.array([v.uv for v in m.vertices]);faces=np.array(m.faces)
tile=np.repeat([x.texture for x in m.materials],[x.vertex_count//3 for x in m.materials])
key,inv=np.unique(faces*16+tile[:,None],return_inverse=True);vid=key//16;tex=key%16;tri=inv.reshape(-1,3)
UV=uv[vid].copy();UV=np.clip(UV,0,1);UV[:,0]=(tex%4+(2+UV[:,0]*1020)/1024)/4;UV[:,1]=1-(tex//4+(2+UV[:,1]*1020)/1024)/4
atlas=Image.new('RGBA',(4096,4096))
for i,t in enumerate(m.textures):
 im=Image.open(t.path).convert('RGBA').resize((1020,1020),Image.Resampling.LANCZOS)
 tileim=Image.fromarray(np.pad(np.asarray(im),((2,2),(2,2),(0,0)),mode='edge'))
 atlas.paste(tileim,((i%4)*1024,(i//4)*1024))
tt=tree(s,384);levels=[]
while True:
 levels.append(np.asarray(atlas)[::-1].tobytes())
 if atlas.width==1:break
 atlas=atlas.resize((atlas.width//2,atlas.height//2),Image.Resampling.BOX)
data=b''.join(levels);tt.update(m_Width=4096,m_Height=4096,m_TextureFormat=4,m_MipCount=len(levels),m_CompleteImageSize=len(data),m_StreamData={'offset':0,'size':0,'path':''});tt['image data']=data;s[384].save_typetree(tt)
order=[c['name'] for c in face['m_Shapes']['channels']]
shapes={};lookup={'まばたき':'Eye_blink','ウィンク':'Eye_blink_L','ウィンク右':'Eye_blink_R','笑い':'Eye_smile','にっこり':'Mouth_smile',**dict(zip('あいうえおん',['Mouth_a','Mouth_i','Mouth_u','Mouth_e','Mouth_o','Mouth_n']))}
for x in m.morphs:
 delta=np.zeros_like(P);delta[[o.index for o in x.offsets]]=np.array([o.offset for o in x.offsets])*axis*scale
 if x.name in lookup:shapes['blendShape1.'+lookup[x.name]]=delta[vid]
 if x.name in ('上','下'):
  for side,sign in [('L',-1),('R',1)]:
   shapes['blendShape1.Eyeblow_'+('up' if x.name=='上' else 'down')+'_'+side]=delta[vid]*(P[vid,0:1]*sign>0)
# Reuse the existing project's Unity mesh serializer.
def align(n):return (n+15)//16*16
def top4(Wd):
    idx = np.argsort(-Wd, 1)[:, :4]
    w = np.take_along_axis(Wd, idx, 1)
    w = np.where(w < 0.0001, 0, w)
    w /= np.maximum(w.sum(1, keepdims=True), 1e-09)
    return (idx.astype('<u4'), w.astype('<f4'))

def write_mesh(t, P, N, UV, Wd, subs, bind, shapes=None, channel_order=None):
    n = len(P)
    I4, W4 = top4(Wd)
    s0 = np.zeros((n, 10), '<f4')
    s0[:, :3] = P
    s0[:, 3:6] = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-09)
    s0[:, 6] = 1
    s0[:, 9] = 1
    s1 = UV.astype('<f4')
    s2 = np.zeros((n, 8), '<u4')
    s2.view('<f4')[:, :4] = W4
    s2[:, 4:] = I4
    data = b''
    offs = []
    for arr in (s0, s1, s2):
        pad = align(len(data)) - len(data)
        data += b'\x00' * pad
        offs.append(len(data))
        data += arr.tobytes()
    vd = t['m_VertexData']
    vd['m_VertexCount'] = n
    vd['m_DataSize'] = data
    ch = vd['m_Channels']
    spec = {0: (0, 0, 0, 3), 1: (0, 12, 0, 3), 2: (0, 24, 0, 4), 4: (1, 0, 0, 2), 12: (2, 0, 0, 4), 13: (2, 16, 10, 4)}
    for i in range(len(ch)):
        s, o, f, d = spec.get(i, (0, 0, 0, 0))
        ch[i].update({'stream': s, 'offset': o, 'format': f, 'dimension': d})
    ib = np.concatenate([s.ravel() for s in subs]).astype('<u4')
    t['m_IndexFormat'] = 1
    t['m_IndexBuffer'] = ib.tobytes()
    tmpl = t['m_SubMeshes'][0]
    newsubs = []
    fb = 0
    for s in subs:
        e = dict(tmpl)
        e = {k: v for k, v in tmpl.items()}
        vs = np.unique(s) if len(s) else np.array([0])
        lo, hi = (P[vs].min(0), P[vs].max(0))
        e.update({'firstByte': fb, 'indexCount': int(s.size), 'topology': 0, 'baseVertex': 0, 'firstVertex': int(vs.min()), 'vertexCount': int(vs.max() - vs.min() + 1), 'localAABB': {'m_Center': dict(zip('xyz', ((lo + hi) / 2).tolist())), 'm_Extent': dict(zip('xyz', ((hi - lo) / 2).tolist()))}})
        newsubs.append(e)
        fb += s.size * 4
    t['m_SubMeshes'] = newsubs
    lo, hi = (P.min(0), P.max(0))
    t['m_LocalAABB'] = {'m_Center': dict(zip('xyz', ((lo + hi) / 2).tolist())), 'm_Extent': dict(zip('xyz', ((hi - lo) / 2).tolist()))}
    t['m_BindPose'] = [{f'e{i}{j}': float(B[i, j]) for i in range(4) for j in range(4)} for B in bind]
    t['m_BonesAABB'] = [{'m_Min': {'x': -1.0, 'y': -1.0, 'z': -1.0}, 'm_Max': {'x': 1.0, 'y': 1.0, 'z': 1.0}} for _ in bind]
    t['m_IsReadable'] = False
    if shapes is not None:
        verts, shs, chs = ([], [], [])
        for nm in channel_order:
            d = shapes.get(nm)
            first = len(verts)
            if d is not None:
                idx = np.where(np.abs(d).max(1) > 1e-06)[0]
                for i in idx:
                    verts.append({'vertex': dict(zip('xyz', d[i].tolist())), 'normal': {'x': 0.0, 'y': 0.0, 'z': 0.0}, 'tangent': {'x': 0.0, 'y': 0.0, 'z': 0.0}, 'index': int(i)})
            shs.append({'firstVertex': first, 'vertexCount': len(verts) - first, 'hasNormals': False, 'hasTangents': False})
            chs.append({'name': nm, 'nameHash': zlib.crc32(nm.encode()), 'frameIndex': len(chs), 'frameCount': 1})
        t['m_Shapes'] = {'vertices': verts, 'shapes': shs, 'channels': chs, 'fullWeights': [100.0] * len(chs)}
    elif 'm_Shapes' in t:
        t['m_Shapes'] = {'vertices': [], 'shapes': [], 'channels': [], 'fullWeights': []}
# Choose winding using source normals.
cross=np.cross(P[faces[:,1]]-P[faces[:,0]],P[faces[:,2]]-P[faces[:,0]])
if np.median((cross*N[faces[:,0]]).sum(1))<0:tri=tri[:,::-1]
visible=np.repeat([mat.diffuse[3]>0 for mat in m.materials],[mat.vertex_count//3 for mat in m.materials])
print('excluded invisible triangles',int((~visible).sum()))
double=np.repeat([x.name in ('DS_M_Apron','DS_M_Sleeve','DS_M_Upper') for x in m.materials],[x.vertex_count//3 for x in m.materials]) & (P[faces,1].mean(1)>1.24)
centers=P[faces].mean(1); material=np.repeat([x.name for x in m.materials],[x.vertex_count//3 for x in m.materials])
shoulder=(np.abs(centers[:,0])>.085)&(np.abs(centers[:,0])<.175)&(centers[:,1]>1.308)&(centers[:,1]<1.435)&(centers[:,2]<.039)
visible &= ~(np.load(here/'covered.npy') & ~((material=='DS_M_Body') & shoulder))

double &= (np.abs(P[faces,0].mean(1))>.08) & (P[faces,1].mean(1)>1.31)
tri=np.concatenate((tri[visible],tri[visible & double,::-1]))
write_mesh(face,position[vid],normal[vid],UV,W[vid],[tri],bind,shapes,order)
face['m_BoneNameHashes']=template['m_BoneNameHashes'];face['m_RootBoneNameHash']=template['m_RootBoneNameHash'];face['m_StreamData']={'offset':0,'size':0,'path':''};s[710].save_typetree(face)
t=tree(l,10538);t['m_Bones']=rig['m_Bones'];t['m_RootBone']=rig['m_RootBone'];t['m_Materials']=[{'m_FileID':2,'m_PathID':154}];t['m_UpdateWhenOffscreen']=True;t['m_AABB']=face['m_LocalAABB'];l[10538].save_typetree(t)
hidden_names={'level3': ['Badge1', 'Body', 'Bottom1', 'Hair1', 'HairPin_Done', 'HairPin_Dot', 'HairPin_Shoot', 'Hair_type2', 'Paka1', 'Socks', 'Top1', 'm_Headphone', 'm_chrismashat', 'm_magicalprincess_beret'], 'sharedassets3.assets': ['Autumn', 'Badge1', 'Badge_Autumn', 'Body1', 'Bottom2', 'Socks', 'Top2', 'Top3']}
for file,d,env in [('level3',l,le),('sharedassets3.assets',s,se)]:
 hidden=hidden_names[file]
 for k,o in d.items():
  if o.type.name=='SkinnedMeshRenderer':
   t=o.read_typetree()
   if owner(d,t) in hidden:
    t['m_Mesh']={'m_FileID':0,'m_PathID':0};o.save_typetree(t)
 if file=='level3':
  # Only the heroine's equipped accessories; other glasses belong to room props.
  for go in (418,807,1700,3072,3863,4067,4869,7408,7007,7544):
   g=tree(d,go)
   transform=g['m_Component'][0]['component']['m_PathID']
   p=tree(d,transform)['m_Father']['m_PathID'];parents=[]
   while p:
    pt=tree(d,p);parents.append(owner(d,pt));p=pt['m_Father']['m_PathID']
   if 'Character_Head' not in parents and go!=7544:continue
   for component in g['m_Component']:
    o=d[component['component']['m_PathID']]
    if o.type.name in ('MeshFilter','SkinnedMeshRenderer'):
     t=o.read_typetree();t['m_Mesh']['m_PathID']=0;o.save_typetree(t)
    elif o.type.name=='Transform':
     t=o.read_typetree();t['m_LocalScale']=dict.fromkeys('xyz',0.0);o.save_typetree(t)
 (base/file).write_bytes(env.file.save())
print('mesh vertices',len(vid),'triangles',len(tri),'mapped shapes',len(shapes),'scale',scale)

import struct
out=base
prefix=('frontHair','sideHair','backHair','ahoge')
T=faces;M=material
ids=[i for i,n in enumerate(names) if n.startswith(prefix)];index={v:k for k,v in enumerate(ids)}
origin=src[ids]*scale+dest[head]-src[source[head]]*scale
fam=np.array([next(k for k,x in enumerate(prefix) if names[i].startswith(x)) for i in ids])
parents=[index.get(m.bones[i].parent,-1) for i in ids];assert all(v<j for j,v in enumerate(parents))
env=UnityPy.load(str(base/'sharedassets3.assets'));o=next(o for o in env.objects if o.path_id==710);t=o.read_typetree();vd=t['m_VertexData'];raw=bytearray(vd['m_DataSize']);n=len(P)
pos=np.frombuffer(raw,'<f4',count=n*10).reshape(n,10)[:,:3]
stream=np.frombuffer(raw,'<u4',offset=((n*40+15)//16*16+n*8+15)//16*16,count=n*8).reshape(n,8)
for i in np.unique(T[np.isin(M,['DS_M_BackHair','DS_M_SideHair','DS_M_FrontHair','DS_M_AHOGE'])]):
 b=m.vertices[i].weight;a=b.weights if b.type==2 else ([1.] if b.type==0 else [b.weights[0],1-b.weights[0]])
 vals={}
 for k,v in zip(b.bones,a):
  k=len(bones)+index[k] if k in index else head
  if v>0:vals[k]=vals.get(k,0)+v
 weights=np.zeros(4,'<f4');keys=np.zeros(4,'<u4')
 for j,(k,v) in enumerate(vals.items()):keys[j]=k;weights[j]=v
 weights/=weights.sum();stream[i,:4]=weights.view('<u4');stream[i,4:]=keys
# A whole temple lock bends progressively, including vertices that the PMX
# assigns to different short chains at the same height.
side=np.unique(T[M=='DS_M_SideHair'])
for sign in (-1,1):
 vertices=side[pos[side,0]*sign>=0]
 k=next(j for j in range(len(ids)) if fam[j]==1 and sign*origin[j,0]>0)
 influence=np.clip((1.635-pos[vertices,1])/.29,0,1)
 influence=influence**2*(3-2*influence)
 stream[vertices,:]=0
 stream[vertices,0]=(1-influence).astype('<f4').view('<u4')
 stream[vertices,1]=influence.astype('<f4').view('<u4')
 stream[vertices,4]=head;stream[vertices,5]=len(bones)+k
defs=[]
for j,i in enumerate(ids):
 q=bind[head]@np.r_[origin[j],1];b=bind[head].copy();b[:3,3]-=q[:3]
 t['m_BindPose'].append({f'e{k}{l}':float(b[k,l]) for k in range(4) for l in range(4)})
 t['m_BoneNameHashes'].append(zlib.crc32(('AkazureStrand'+str(j)).encode()))
 defs.append(struct.pack('<ii3f',parents[j],int(fam[j]),*q[:3]))
t['m_VertexData']['m_DataSize']=bytes(raw);o.save_typetree(t);(out/'sharedassets3.assets').write_bytes(env.file.save())
(out/'rig.bin').write_bytes(struct.pack('<iii',len(bones),head,len(ids))+b''.join(defs))
