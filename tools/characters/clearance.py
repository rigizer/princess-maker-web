"""clearance.py <style>: measures a built style and writes styles/<style>/hair/clearance.json, the table that keeps the hair off the clothes
(clear_back and clear_front in shared/hair/hairkit.py). Run it with the same Python after release.sh, then build the style again.
The assembled model is posed, aged and shaped as the game does it: every pose, ages 13, 18 and 30, body sliders at rest and at both ends.
Kept are the rearmost, the frontmost and the highest surface without the hair, in the frame of the head."""
import json,os,struct,subprocess,sys,numpy as np,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
T=os.path.dirname(os.path.abspath(__file__));N_=sys.argv[1]
B_=f'{T}/build/{N_}/{N_}';cfg=json.load(open(B_+'.json'));d=open(B_+'_raw.glb','rb').read();n=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+n]);BIN=d[28+n:]
CT={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def raw(bvi,off,ct,nc,count):
    bv=J['bufferViews'][bvi];dt=np.dtype(CT[ct]);st=bv.get('byteStride') or dt.itemsize*nc;return np.ndarray((count,nc),dt,BIN,bv.get('byteOffset',0)+off,(st,dt.itemsize)),dt
def acc(i):
    a=J['accessors'][i];nc=NC[a['type']];dt=np.dtype('f4')
    if 'bufferView' in a:r,dt=raw(a['bufferView'],a.get('byteOffset',0),a['componentType'],nc,a['count']);r=r.astype(float if dt.kind=='f' else np.int64)
    else:r=np.zeros((a['count'],nc))
    if 'sparse' in a:
        s=a['sparse'];ix,_=raw(s['indices']['bufferView'],s['indices'].get('byteOffset',0),s['indices']['componentType'],1,s['count']);vl,_=raw(s['values']['bufferView'],s['values'].get('byteOffset',0),a['componentType'],nc,s['count']);r=r.astype(float);r[ix[:,0].astype(int)]=vl
    return r/np.iinfo(dt).max if a.get('normalized') else r
N=J['nodes'];par={c:i for i,x in enumerate(N) for c in x.get('children',[])};skin=J['skins'][0];JT=skin['joints'];IB=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);names=[N[j]['name'] for j in JT];hi=names.index('head')
def local(t,q,s):
    x,y,z,w=q;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);m=np.eye(4);m[:3,:3]=R*np.asarray(s);m[:3,3]=t;return m
has=lambda *k:np.array([any(x in n for x in k) for n in names]);HANDB=has('Hand','Thumb','Index','Middle','Ring','Little');LOWB=HANDB|has('LowerArm')|np.array([n.startswith('sleeve_') for n in names]);ARMB=LOWB|has('UpperArm','Shoulder');HEADB=np.array([n=='head' or n.startswith('hair_') for n in names]);PROPB=np.array([n.startswith('prop_') for n in names])
P_,JJ,WW,F_,G_,TT,MAT=[],[],[],[],[],{},[];k0=0
for nd in N:
    if 'mesh' not in nd or 'skin' not in nd:continue
    me=J['meshes'][nd['mesh']]
    for p in me['primitives']:
        m=J['materials'][p['material']]['name'];P=acc(p['attributes']['POSITION']);jj=acc(p['attributes']['JOINTS_0']).astype(int);w=acc(p['attributes']['WEIGHTS_0']);w=w/np.maximum(w.sum(1,keepdims=True),1e-9);F=acc(p['indices']).astype(int).reshape(-1,3)
        if m in('face','iris'):continue
        W=lambda b:((w*b[jj]).sum(1))[F].mean(1);g=np.full(len(F),'',dtype='U8');hd,pr,lo,ar,ha=W(HEADB),W(PROPB),W(LOWB),W(ARMB),W(HANDB)
        if m=='hair':g[:]='hair'
        elif m=='skin_face':g[:]='head'
        elif m=='skin':g[:]='trunk';g[ar>.5]='';g[lo>.6]='hand'
        else:g[:]='clothes';g[ar>.15]='';g[(lo>.6)]='sleeve';g[hd>.98]='hat';g[pr>.5]='prop'
        for nm,t in zip(me.get('extras',{}).get('targetNames',[]),p.get('targets',[])):TT.setdefault(nm,[]).append((k0,acc(t['POSITION'])))
        P_.append(P);JJ.append(jj);WW.append(w);F_.append(F+k0);G_.append(g);k0+=len(P)
P,JJ,WW,F,GR=map(np.concatenate,(P_,JJ,WW,F_,G_));print('triangles',{str(a):int(b) for a,b in zip(*np.unique(GR,return_counts=True))})
ENDS={'rest':{},'full':dict(build=100,bust=102,waist=82,hips=108),'slim':dict(build=0,bust=78,waist=54,hips=80)}
js="import('%s').then(m=>{const c=JSON.parse(require('fs').readFileSync('%s')),E=%s,o={};for(const a of [13,18,30])for(const e in E){const v={...c.defaults,height:undefined,age:a,...E[e]},f=m.figure(c,v);o[a+'_'+e]={scales:f.scales,morphs:{...m.sliders(c,v),...f.morphs}}}console.log(JSON.stringify(o))})"%(os.path.abspath(T+'/shared/body/recipe.mjs'),B_+'.json',json.dumps(ENDS))
REC=json.loads(subprocess.check_output(['node','-e',js]));YUP=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1);poses=[p for p in cfg['poses'] if p!='joined']
def scene(rc,pose,headframe=False):
    pq=cfg['poses'][pose];W={}
    def world(i):
        if i not in W:nd=N[i];s=rc['scales'].get(nd['name']);l=local(nd.get('translation',[0,0,0]),pq.get(nd['name'],nd.get('rotation',[0,0,0,1])),[s]*3 if s else nd.get('scale',[1,1,1]));W[i]=(world(par[i]) if i in par else np.eye(4))@l
        return W[i]
    B=np.stack([world(j)@IB[q] for q,j in enumerate(JT)]);p=P.copy();mo={k:v for k,v in rc['morphs'].items() if v}
    for nm in TT:
        if '__' in nm:
            v=1
            for x in nm.split('__'):v*=mo.get(x,0)
            if v:mo[nm]=v
    for nm,v in mo.items():
        for o,t in TT.get(nm,[]):p[o:o+len(t)]+=t*v
    q=np.einsum('vk,vkij,vj->vi',WW,B[JJ],np.concatenate([p,np.ones((len(p),1))],1))
    if headframe:q=q@np.linalg.inv(B[hi]).T
    return YUP(q[:,:3])
def tree(X,f):return BVHTree.FromPolygons(X.tolist(),f.tolist())
xs=np.round(np.arange(0,.301,.01),3);zs=np.round(np.arange(.30,1.441,.01),3);ys=np.round(np.arange(-.14,.181,.01),3);Bk=np.full((len(zs),len(xs)),-1.);Fr=np.full((len(zs),len(xs)),1.);Zt=np.zeros((len(ys),len(xs)))
al=np.isin(GR,('hair','hat','head'),invert=True);arm=np.isin(GR,('hand','sleeve','prop'))
for k,rc in REC.items():
    for pose in poses:
        X=scene(rc,pose,True);t=tree(X,F[al]);tf=tree(X,F[al&~arm])
        for j,x in enumerate(xs):
            for s in(1,-1):
                for i,z in enumerate(zs):
                    b=t.ray_cast(V((s*x,1,z)),V((0,-1,0)))[0];f=tf.ray_cast(V((s*x,-1,z)),V((0,1,0)))[0]
                    if b:Bk[i,j]=max(Bk[i,j],b.y)
                    if f:Fr[i,j]=min(Fr[i,j],f.y)
                for i,y in enumerate(ys):
                    h=t.ray_cast(V((s*x,y,1.46)),V((0,0,-1)))[0]
                    if h:Zt[i,j]=max(Zt[i,j],h.z)
from scipy.ndimage import maximum_filter as mx,minimum_filter as mn
out=f'{T}/styles/{N_}/hair/clearance.json';json.dump(dict(x=xs.tolist(),z=zs.tolist(),y=ys.tolist(),y_back=np.round(mx(Bk,3),4).tolist(),y_front=np.round(mn(Fr,3),4).tolist(),z_top=np.round(mx(Zt,3),4).tolist()),open(out,'w'));print('wrote',os.path.abspath(out))
