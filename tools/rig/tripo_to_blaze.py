import sys, io; sys.path.insert(0, __import__("os").path.dirname(__file__))
from glb import *
from PIL import Image
C=GLB(sys.argv[1]); B=GLB(sys.argv[2]); OUT=sys.argv[3]
cj=C.j; bj=B.j
CW,_=worlds(cj); BW,bpar=worlds(bj)
cname={n.get('name'):i for i,n in enumerate(cj['nodes'])}
bname={n.get('name'):i for i,n in enumerate(bj['nodes'])}
csk=cj['skins'][0]; bsk=bj['skins'][0]
cIBM=C.acc(csk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
T=CW[csk['joints'][0]]@cIBM[0]
PC=lambda n: CW[cname[n]][:3,3]
pr=cj['meshes'][0]['primitives'][0]; at=pr['attributes']
pos=C.acc(at['POSITION']); nor=C.acc(at['NORMAL']); uv=C.acc(at['TEXCOORD_0']); idx=C.acc(pr['indices']).ravel()
J=C.acc(at['JOINTS_0']); Wt=C.acc(at['WEIGHTS_0']).astype(np.float64)
pos=(T[:3,:3]@pos.T).T+T[:3,3]; nor=(T[:3,:3]@nor.T).T
# ---- joint mapping (Blaze/mixamo name -> Tripo node) ----
M={'Hips':None,'Spine':'Waist','Spine1':'Spine01','Spine2':'Spine02','Neck':'NeckTwist01','Head':'Head'}
for s,t in [('Left','L_'),('Right','R_')]:
    M.update({s+'UpLeg':t+'Thigh',s+'Leg':t+'Calf',s+'Foot':t+'Foot',s+'ToeBase':t+'ToeBase',
              s+'Shoulder':t+'Clavicle',s+'Arm':t+'Upperarm',s+'ForeArm':t+'Forearm',s+'Hand':t+'Hand'})
PELVIS='Pelvis'
# newer Tripo exports already use Mixamo names: map every bone (fingers too) one to one
MIX=all(cj['nodes'][i].get('name','').startswith('mixamorig:') for i in csk['joints'])
if MIX: M={n.split(':')[1]:n for n in (cj['nodes'][i]['name'] for i in csk['joints'])}; M['Hips']=None; PELVIS='mixamorig:Hips'
bj_names=[bj['nodes'][i]['name'] for i in bsk['joints']]
short=lambda n:n.split(':')[1]
PB={short(bj['nodes'][i]['name']):BW[i][:3,3] for i in bsk['joints']}
RB={}
for i in bsk['joints']:
    R=BW[i][:3,:3]; U,_,Vt=np.linalg.svd(R); RB[short(bj['nodes'][i]['name'])]=U@Vt
P={}
for k,v in M.items():
    if v: P[k]=PC(v).copy()
# hips: keep blaze's hips-above-thigh ratio so the clip's hip height puts feet on the ground
thy=(P['LeftUpLeg'][1]+P['RightUpLeg'][1])/2; bthy=(PB['LeftUpLeg'][1]+PB['RightUpLeg'][1])/2
P['Hips']=np.array([PC(PELVIS)[0], thy*PB['Hips'][1]/bthy, PC(PELVIS)[2]])
s=PB['Hips'][1]/P['Hips'][1]
print('scale',s)
for k in P: P[k]=P[k]*s
pos=pos*s
children={}
for i in bsk['joints']:
    p=bpar.get(i)
    if p is not None and p in bsk['joints']: children.setdefault(short(bj['nodes'][p]['name']),[]).append(short(bj['nodes'][i]['name']))
parent={c:p for p,cs in children.items() for c in cs}
prim={'Hips':'Spine','Spine2':'Neck','Head':None}
def arc(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=np.dot(a,b)
    if np.linalg.norm(v)<1e-9: return np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K*(1/(1+c))
order=[]
def walk(n):
    order.append(n)
    for c in children.get(n,[]): walk(c)
walk('Hips')
D={}
for n in order:
    cs=children.get(n,[])
    pc=prim.get(n, (cs[0] if len(cs)==1 else next((c for c in cs if 'Middle1' in c),None)))
    if n in ('Hips','Neck','Head'): D[n]=np.eye(3)
    elif n.endswith('Hand'): D[n]=D[parent[n]]
    elif pc and pc in P and n in P: D[n]=arc(PB[pc]-PB[n], P[pc]-P[n])
    else: D[n]=D.get(parent.get(n),np.eye(3))
    if n not in P: P[n]=P[parent[n]]+D[parent[n]]@(PB[n]-PB[parent[n]])*s
import os
if os.environ.get("DBG"):
    for n in ["Hips","Spine2","LeftShoulder","LeftArm","LeftForeArm","LeftHand","LeftHandMiddle1","RightArm","RightForeArm","RightHand","Neck","Head"]: print(n,np.round(P[n],3),np.round(PB[n],3),round(float(np.degrees(np.arccos(np.clip((np.trace(D[n])-1)/2,-1,1)))),1))
Mw={}
for n in order:
    m=np.eye(4); m[:3,:3]=D[n]@RB[n]; m[:3,3]=P[n]; Mw[n]=m
# ---- weights ----
cj_names=[cj['nodes'][i]['name'] for i in csk['joints']]
inv={v:k for k,v in M.items() if v}
inv.update({k:('LeftHand' if k.startswith('L_') else 'RightHand') for k in cj_names if any(f in k for f in ('Pinky','Ring','Mid','Index','Thumb'))})
inv.update({'BoneRoot':'Hips','Pelvis':'Hips','Hip':'Hips','R_UpperarmTwist02':'RightArm','L_UpperarmTwist02':'LeftArm'})
if MIX: inv={n:n.split(':')[1] for n in cj_names}
jmap=np.array([order.index(inv[n]) for n in cj_names])
nv=len(pos); acc=np.zeros((nv,len(order)))
for k in range(4): np.add.at(acc,(np.arange(nv),jmap[J[:,k]]),Wt[:,k])
top=np.argsort(-acc,1)[:,:4]; tw=np.take_along_axis(acc,top,1); tw/=tw.sum(1,keepdims=True)
tw[tw<1e-4]=0; tw/=tw.sum(1,keepdims=True)
# ---- texture ----
ti=cj['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']
img=Image.open(io.BytesIO(C.view(cj['images'][cj['textures'][ti]['source']]['bufferView']))).convert('RGB')
print('tex',img.size)
TS=int(sys.argv[4]) if len(sys.argv)>4 else 1024
img=img.resize((TS,TS),Image.LANCZOS); bio=io.BytesIO(); img.save(bio,'JPEG',quality=86); tex=bio.getvalue()
# ---- write glb ----
binb=bytearray(); views=[]; accs=[]
def addview(b,target=None):
    while len(binb)%4: binb.append(0)
    v={'buffer':0,'byteOffset':len(binb),'byteLength':len(b)}
    if target: v['target']=target
    binb.extend(b); views.append(v); return len(views)-1
def addacc(arr,ct,typ,target=None,minmax=False,norm=False):
    a={'bufferView':addview(arr.tobytes(),target),'componentType':ct,'count':len(arr),'type':typ}
    if minmax: a['min']=arr.min(0).tolist(); a['max']=arr.max(0).tolist()
    if norm: a['normalized']=True
    accs.append(a); return len(accs)-1
nodes=[]; nid={}
for n in order: nid[n]=len(nodes); nodes.append({'name':'mixamorig:'+n})
for n in order:
    pm=Mw[parent[n]] if n in parent else np.eye(4)
    L=np.linalg.inv(pm)@Mw[n]; q=m2q(L[:3,:3]); q/=np.linalg.norm(q)
    nd=nodes[nid[n]]; nd['rotation']=q.tolist(); nd['translation']=L[:3,3].tolist()
    if children.get(n): nd['children']=[nid[c] for c in children[n]]
ibm=np.stack([np.linalg.inv(Mw[n]).T for n in order]).astype(np.float32).reshape(-1,16)
mesh_node=len(nodes); nodes.append({'name':'zera_body','mesh':0,'skin':0})
arm=len(nodes); nodes.append({'name':'Armature','children':[nid['Hips'],mesh_node]})
nor=nor/np.linalg.norm(nor,axis=1,keepdims=True)
prim_={'attributes':{'POSITION':addacc(pos.astype(np.float32),5126,'VEC3',34962,True),'NORMAL':addacc(nor.astype(np.float32),5126,'VEC3',34962),
 'TEXCOORD_0':addacc(uv.astype(np.float32),5126,'VEC2',34962),'JOINTS_0':addacc(top.astype(np.uint8),5121,'VEC4',34962),
 'WEIGHTS_0':addacc(tw.astype(np.float32),5126,'VEC4',34962)},'indices':addacc((idx.astype(np.uint16) if nv<65535 else idx.astype(np.uint32)),5123 if nv<65535 else 5125,'SCALAR',34963),'material':0}
ib=addacc(ibm,5126,'MAT4'); imv=addview(tex)
gj={'asset':{'version':'2.0','generator':'gamezera rig tool'},'scene':0,'scenes':[{'nodes':[arm]}],'nodes':nodes,
 'meshes':[{'name':'zera_body','primitives':[prim_]}],'skins':[{'joints':[nid[n] for n in order],'inverseBindMatrices':ib,'skeleton':nid['Hips']}],
 'materials':[{'name':'zera_body','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.75},'doubleSided':True}],
 'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987}],'images':[{'bufferView':imv,'mimeType':'image/jpeg'}],
 'accessors':accs,'bufferViews':views,'buffers':[{'byteLength':len(binb)}]}
while len(binb)%4: binb.append(0)
gj['buffers'][0]['byteLength']=len(binb)
js=json.dumps(gj,separators=(',',':')).encode()
while len(js)%4: js+=b' '
out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(binb))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(binb),0x004E4942)+bytes(binb)
open(OUT,'wb').write(out); print('wrote',OUT,len(out))
