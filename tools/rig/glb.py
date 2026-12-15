import json,struct,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class GLB:
    def __init__(s,p):
        b=open(p,'rb').read(); l=struct.unpack('<I',b[12:16])[0]
        s.j=json.loads(b[20:20+l]); o=20+l; bl=struct.unpack('<I',b[o:o+4])[0]; s.bin=b[o+8:o+8+bl]
    def view(s,i):
        v=s.j['bufferViews'][i]; o=v.get('byteOffset',0); return s.bin[o:o+v['byteLength']]
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0)
        dt=CT[a['componentType']]; n=NC[a['type']]; st=v.get('byteStride')
        if st and st!=np.dtype(dt).itemsize*n:
            raw=np.frombuffer(s.bin,np.uint8,a['count']*st,o).reshape(-1,st)[:,:np.dtype(dt).itemsize*n].copy()
            arr=raw.view(dt).reshape(a['count'],n)
        else: arr=np.frombuffer(s.bin,dt,a['count']*n,o).reshape(a['count'],n).copy()
        if a.get('normalized'): arr=arr.astype(np.float32)/np.iinfo(dt).max
        return arr
def q2m(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def m2q(m):
    t=np.trace(m)
    if t>0: s=np.sqrt(t+1)*2; return np.array([(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,.25*s])
    i=np.argmax(np.diag(m))
    if i==0: s=np.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; return np.array([.25*s,(m[0,1]+m[1,0])/s,(m[0,2]+m[2,0])/s,(m[2,1]-m[1,2])/s])
    if i==1: s=np.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; return np.array([(m[0,1]+m[1,0])/s,.25*s,(m[1,2]+m[2,1])/s,(m[0,2]-m[2,0])/s])
    s=np.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; return np.array([(m[0,2]+m[2,0])/s,(m[1,2]+m[2,1])/s,.25*s,(m[1,0]-m[0,1])/s])
def local(n):
    if 'matrix' in n: return np.array(n['matrix'],float).reshape(4,4).T
    M=np.eye(4); S=np.diag(n.get('scale',[1,1,1])); R=q2m(n.get('rotation',[0,0,0,1]))
    M[:3,:3]=R@S; M[:3,3]=n.get('translation',[0,0,0]); return M
def worlds(j):
    par={}
    for i,n in enumerate(j['nodes']):
        for c in n.get('children',[]): par[c]=i
    W={}
    def w(i):
        if i in W: return W[i]
        L=local(j['nodes'][i]); W[i]=(w(par[i])@L) if i in par else L; return W[i]
    for i in range(len(j['nodes'])): w(i)
    return W,par
