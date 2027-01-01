"""Merge body/body.blend with the face, hair and outfit -> princess.glb + princess.json. Any part may be missing.
   Parts are read from ../<part>/. Vertex colours keep all four channels.
   python assemble.py [--face=f.blend] [--hair=f.blend] [--outfit=f.blend] [--skip=face,hair,outfit] [--keep-slip] [--no-occlusion] [--no-compress] [--out=/path/prefix]"""
from common import *
import json,re,subprocess,collections,numpy as np
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
import poses,figure,occlude
sys.path.insert(0,TOP);import stylecfg as SC
ARGS=sys.argv[1:];base=lambda s:re.sub(r'\.\d{3}$','',s);warn=[]
def W(s):warn.append(s);print('WARN',s)
bpy.ops.wm.open_mainfile(filepath=ROOT+'/body.blend');sc=bpy.context.scene;arm=bpy.data.objects['Armature'];arm.data.pose_position='REST'
have={}
SKIP=next((a[7:] for a in ARGS if a.startswith('--skip=')),'').split(',');SRC={}
def find(tag):
    g=next((a.split('=',1)[1] for a in ARGS if a.startswith('--'+tag+'=')),None)
    if g:return os.path.abspath(g)
    for f in(f'{TOP}/{tag}/{tag}.blend',):
        if os.path.exists(f):return f
def bring(tag):
    f=find(tag)
    if not f or tag in SKIP:return []
    SRC[tag]=f;print('PART',tag,f)
    with bpy.data.libraries.load(f,link=False) as(a,b):b.objects=[o for o in a.objects if base(o) not in('Body','Tights','UnderSlip','Slip','HeadPlaceholder')]
    ob=[o for o in b.objects if o];[sc.collection.objects.link(o) for o in ob if o.name not in sc.collection.all_objects];bpy.context.view_layer.update()
    am=[o for o in ob if o.type=='ARMATURE'];ms=[o for o in ob if o.type=='MESH' and not o.hide_render and not o.name.startswith('_')]
    for a in am:
        off=[]
        new=[x for x in a.data.bones if x.name not in arm.data.bones];M=a.matrix_world
        for x in a.data.bones:
            y=arm.data.bones.get(x.name)
            if y and(M@x.head_local-y.head_local).length>5e-4:off.append(((M@x.head_local-y.head_local).length*1000,x.name))
        if off:W(f'{tag}.blend was made for an older body: {len(off)} bones differ, worst {max(off)[1]} by {max(off)[0]:.1f} mm; rebuild it')
        if new:
            info=[(x.name,x.parent.name if x.parent else 'root',M@x.head_local,M@x.tail_local,M.to_3x3()@x.z_axis) for x in new]
            bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT')
            for n,p,h,t,z in info:
                e=arm.data.edit_bones.new(n);e.head,e.tail=h,t;e.parent=arm.data.edit_bones[p];e.align_roll(z)
            bpy.ops.object.mode_set(mode='OBJECT')
    for o in ms:
        mw=o.matrix_world.copy();o.parent=None;o.matrix_world=Matrix()
        o.data=o.data.copy() if o.data.users>1 else o.data;o.data.transform(mw,shape_keys=True)
        if mw.determinant()<0:o.data.flip_normals()
        for m in list(o.modifiers):
            if m.type!='ARMATURE':
                if o.data.shape_keys:W(f'{tag}: {o.name} has unapplied modifier {m.name} and shape keys: dropped');o.modifiers.remove(m)
                else:
                    with bpy.context.temp_override(object=o,active_object=o):bpy.ops.object.modifier_apply(modifier=m.name)
            else:o.modifiers.remove(m)
        sk=o.data.shape_keys
        for g in o.vertex_groups:
            if g.name not in arm.data.bones:W(f'{tag}: {o.name} group {g.name} has no bone')
        un=sum(1 for v in o.data.vertices if not any(x.weight>0 for x in v.groups))
        if un:W(f'{tag}: {o.name} has {un} unweighted vertices -> hips/head');(o.vertex_groups.get('head' if tag in('face','hair') else 'hips') or o.vertex_groups.new(name='head' if tag in('face','hair') else 'hips')).add([v.index for v in o.data.vertices if not any(x.weight>0 for x in v.groups)],1,'REPLACE')
    for o in ob:
        if o not in ms:bpy.data.objects.remove(o)
    have[tag]=[o.name for o in ms];return ms
head,hair,gown=bring('face'),bring('hair'),bring('outfit');head_=head
for _m in bpy.data.materials:                          # colours and shader settings of the style
    _b=base(_m.name);_c=SC.get('COLOURS',{})
    if _b=='hair' and _c.get('tip'):_m['soft_tip']=_c['tip']
    for _k,_v in (SC.get('SHADER',{}).get('skin' if _b=='skin_face' else _b,{})|SC.get('SHADER',{}).get(_b,{})).items():_m['soft_'+_k]=_v
ms=[bpy.data.objects[n] for n in('Body','Tights','UnderSlip')]+([] if gown and '--keep-slip' not in ARGS else [bpy.data.objects['Slip']])+([bpy.data.objects['HeadPlaceholder']] if not head else [])+head+hair+gown
for o in list(sc.objects):
    if o.type!='ARMATURE' and o not in ms:bpy.data.objects.remove(o)
# ---- outfit.json: hidden triangles, and the tights' place in the trim atlas
import bmesh
def side_json(tag):
    d=os.path.dirname(SRC[tag]);o={}
    for f in(tag+'.json','springs.json') if tag in SRC else():
        if os.path.exists(d+'/'+f):o[f[:-5]]=json.load(open(d+'/'+f))
    return o
OJ=side_json('outfit').get('outfit',{}) if gown else {};cs=OJ.get('coveredSkin')
if cs:
    def cov(q):
        for c in cs.get('capsules',[]):
            A,B=Vector(c['a']),Vector(c['b']);d=B-A;t=(q-A).dot(d)/d.dot(d)
            if 0<=t<=1 and(q-A-d*t).length<c['radius']:return True
        return any(all(b['min'][k]<=q[k]<=b['max'][k] for k in(0,1,2)) for b in cs.get('boxes',[]))
    for n in('Body','Tights','UnderSlip'):
        b=bpy.data.objects[n];bm=bmesh.new();bm.from_mesh(b.data);n0=len(bm.faces);hid={v:cov(v.co) for v in bm.verts};bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(hid[v] for v in f.verts)],context='FACES')
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');print('covered',n,n0-len(bm.faces),'of',n0,'faces removed');bm.to_mesh(b.data);bm.free()
pt=OJ.get('tightsPatch')
for _n in OJ.get('drop',[]):                             # parts of the body that this outfit replaces completely: Tights, UnderSlip
    b=bpy.data.objects[_n];bm=bmesh.new();bm.from_mesh(b.data);bmesh.ops.delete(bm,geom=list(bm.verts),context='VERTS');bm.to_mesh(b.data);bm.free()
if gown and len(bpy.data.objects['UnderSlip'].data.vertices) and len(bpy.data.objects['Tights'].data.vertices):                                                  # tights hidden inside the opaque under-slip
    us=np.array([v.co[:] for v in bpy.data.objects['UnderSlip'].data.vertices]);zl=us[:,2].min()+.035;b=bpy.data.objects['Tights'];bm=bmesh.new();bm.from_mesh(b.data);n0=len(bm.faces)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(v.co.z>zl for v in f.verts)],context='FACES');print('tights under the slip above z',round(zl,3),n0-len(bm.faces),'faces removed');bm.to_mesh(b.data);bm.free()
gt=next((m for o in gown for m in o.data.materials if base(m.name)=='gown_trim'),None)   # the gown's own, not the hair bow's
if pt and gt:
  for n in('Tights','UnderSlip'):
    t=bpy.data.objects[n]
    if not t.data.polygons:continue
    u=t.data.uv_layers[0].data;v=np.empty(len(u)*2);u.foreach_get('uv',v);v=v.reshape(-1,2);u.foreach_set('uv',(np.array(pt[:2])+v*(np.array(pt[2:])-pt[:2])).ravel());t.data.materials[0]=gt
# ---- the two halves of the overskirt meet at the centre back: one normal on the join, so the light does not break there
for o in gown:
    me=o.data;X=np.array([v.co for v in me.vertices]);lv=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',lv);N=np.array([l.vector for l in me.corner_normals]);vn=np.zeros_like(X);vn[lv]=N;n=0
    c=[i for i in np.nonzero((abs(X[:,0])<2e-4)&(X[:,1]>0))[0]]
    for a,i in enumerate(c):
        for j in c[a+1:]:
            if np.linalg.norm(X[i]-X[j])<2e-4 and .9<vn[i]@vn[j]<.9999:m=vn[i]+vn[j];m/=np.linalg.norm(m);vn[i]=vn[j]=m;n+=1
    if n:
        t=np.isin(lv,c);N[t]=vn[lv[t]];me.normals_split_custom_set(N.tolist())
    print('back join: normals shared on',n,'pairs')
# ---- fixed neck normals (and seam check)
import math
from design import neckloop,unit
_p=neckloop(32,1.345);nl=dict(positions=_p.tolist(),normals=[unit([p[0]/.032**2,(p[1]-.010)/.035**2,0]).tolist() for p in _p])   # shared joint
kd=KDTree(32);[kd.insert(p,i) for i,p in enumerate(nl['positions'])];kd.balance();seam=0
NL={}
for o in ms:
    hit={}
    for v in o.data.vertices:
        q,i,d=kd.find(v.co)
        if d<2e-4:hit[v.index]=i
    if hit and('skin'==base(o.data.materials[0].name) or o in head):
        N=np.array([l.vector for l in o.data.corner_normals]);lv=np.empty(len(o.data.loops),int);o.data.loops.foreach_get('vertex_index',lv)
        for v,i in hit.items():N[lv==v]=nl['normals'][i];o.data.vertices[v].co=nl['positions'][i]
        NL[o.name]=(N,len(set(hit.values())))
for n,(N,k) in NL.items():
    bpy.data.objects[n].data.normals_split_custom_set(N.tolist());print('neck loop',n,k,'/32')
if head and max([NL[o.name][1] for o in head if o.name in NL] or [0])<32:W('face mesh does not contain all 32 neck loop vertices')
# ---- outfit parts without the age morphs get them from the shared field
import deform
for o in gown:
    kb=o.data.shape_keys.key_blocks if o.data.shape_keys else {};ms_=[n for n in('age_young','age_mature') if n not in kb]
    if ms_:W(f'outfit: {o.name} has no {ms_}: added from deform.py');deform.add_body_morphs(o,ms_)
# ---- same material name with different images: the hair's bow moves into a free corner of the gown's image, flat outfit metal onto the gold strip of the hair's metal map
def img(m):return next((n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image),None) if m and m.node_tree else None
gm=next((m for o in gown for m in o.data.materials if base(m.name)=='gown_main'),None);old_gm=set()
for o in ms:                                          # the hair bow may already use the gown's material: it is drawn on the same ribbon patches, so the gown's current picture is used
    for mi,m in enumerate(o.data.materials):
        if o not in gown and gm and m!=gm and base(m.name)=='gown_main':o.data.materials[mi]=gm;old_gm.add(m);print('hair bow uses gown_main directly')
# ears_<id>: ornament position for one particular head. The head names itself (custom property face_id on its object), or else its folder does.
FACE_ID=next((o['face_id'] for o in head if 'face_id' in o.keys()),os.path.basename(os.path.dirname(SRC['face'])) if 'face' in SRC else '')
for o in hair:
    sk=o.data.shape_keys
    for k in [k for k in(sk.key_blocks if sk else []) if k.name.startswith('ears_')]:
        if k.name=='ears_'+FACE_ID:
            n3=len(o.data.vertices)*3;b0=np.empty(n3);x=np.empty(n3);sk.key_blocks[0].data.foreach_get('co',b0);k.data.foreach_get('co',x);d_=x-b0
            for q in sk.key_blocks:
                if q!=k:q.data.foreach_get('co',x);q.data.foreach_set('co',x+d_)
            sk.key_blocks[0].data.foreach_get('co',x);o.data.vertices.foreach_set('co',x);print(k.name,'baked')
        else:print(k.name,'dropped: the head is',FACE_ID)
        o.shape_key_remove(k)
gone=set()
def faces(o,mi):return [l for p in o.data.polygons if p.material_index==mi for l in p.loop_indices]
def room(m,w,h):
    """lower left pixel of a w x h rectangle of m's image that no triangle uses, or None"""
    W_,H_=img(m).size;C=16;G=np.zeros((H_//C,W_//C),int)
    for o in ms:
        for i,x in enumerate(o.data.materials):
            if x==m:
                for p in o.data.polygons:
                    if p.material_index==i:
                        q=np.array([o.data.uv_layers[0].data[l].uv[:] for l in p.loop_indices])*(W_,H_)/C;a_=np.floor(q.min(0)-.5).astype(int).clip(0);b_=np.ceil(q.max(0)+.5).astype(int);G[a_[1]:b_[1],a_[0]:b_[0]]=1
    S=np.pad(G.cumsum(0).cumsum(1),((1,0),(1,0)));cw,ch=-(-w//C),-(-h//C);T=S[ch:,cw:]-S[:-ch,cw:]-S[ch:,:-cw]+S[:-ch,:-cw];y,x=np.nonzero(T==0)
    return (int(x[0])*C,int(y[0])*C) if len(x) else None
bows=[(o,mi) for o in ms if o not in gown for mi,m in enumerate(o.data.materials) if base(m.name)=='gown_trim' and m!=gt and img(m)] if gt and gm else []
for o,mi in bows:
    m=o.data.materials[mi];S=img(m);w,h=S.size;B=np.empty(w*h*4,np.float32);S.pixels.foreach_get(B);B=B.reshape(h,w,4);L=faces(o,mi);U=o.data.uv_layers[0].data
    u=np.array([U[l].uv[:] for l in L]);x0,y0=np.floor(u.min(0)*(w,h)).astype(int).clip(0);x1,y1=np.minimum(np.ceil(u.max(0)*(w,h)).astype(int),(w,h));B=B[y0:y1,x0:x1]
    spot=None
    for k in(1,2,4):
        ch_,cw_=(B.shape[0]//k)*k,(B.shape[1]//k)*k;b=B[:ch_,:cw_].reshape(ch_//k,k,cw_//k,k,4).mean((1,3))
        for t in(gm,gt):
            r=room(t,b.shape[1]+16,b.shape[0]+16)
            if r:spot=(t,r,b);break
        if spot:break
    if not spot:W('no free space in the gown images for the bow; kept as its own material');m.name='gown_bow';continue
    t,(ax_,ay_),b=spot
    if t==gm:                                         # the dress colour multiplies this image: divide it out, so the bow looks as painted at the default colour and follows the slider
        s2l=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);l2s=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055);h_=OJ.get('colours',{}).get('gown_main','#CCCAFC');b=b.copy();b[...,:3]=l2s(np.clip(s2l(b[...,:3])/s2l(np.array([int(h_[i:i+2],16)/255 for i in(1,3,5)])),0,1))
    D_=img(t);W_,H_=D_.size;A=np.empty(W_*H_*4,np.float32);D_.pixels.foreach_get(A);A=A.reshape(H_,W_,4);A[ay_:ay_+b.shape[0]+16,ax_:ax_+b.shape[1]+16]=np.pad(b,((8,8),(8,8),(0,0)),mode='edge');D_.pixels.foreach_set(A.ravel());D_.update();D_.pack()
    for l,(p,q) in zip(L,u):U[l].uv=((ax_+8+(p*w-x0)/(x1-x0)*b.shape[1])/W_,(ay_+8+(q*h-y0)/(y1-y0)*b.shape[0])/H_)
    o.data.materials[mi]=t;gone.add(m);print('bow image placed in',t.name,'at',(ax_,ay_),'size 1/%d'%k)
for m in gone:m.name='_moved'                       # otherwise the gown's own trim would be folded into the bow's old material below
hm=next((m for o in ms if o not in gown for m in o.data.materials if base(m.name)=='metal' and img(m)),None)
def gold_spot(im,want=(.93,.72,.33)):
    """middle of the calmest 16 px tile of the metal picture that is nearest to the gown's gold"""
    w,h=im.size;A=np.empty(w*h*4,np.float32);im.pixels.foreach_get(A);B=A.reshape(h,w,4)[:h//16*16,:w//16*16,:3].reshape(h//16,16,w//16,16,3);m,s_=B.mean((1,3)),B.std((1,3)).sum(-1);k=np.linalg.norm(m-np.array(want),axis=-1)+s_*3;y,x=np.unravel_index(k.argmin(),k.shape);print('gold at',(x,y),np.round(m[y,x],2));return((x+.5)*16/w,(y+.5)*16/h)
if hm:
    spot_=None
    for g in gown:
        for mi,m in enumerate(g.data.materials):
            if base(m.name)=='metal' and not img(m):
                spot_=spot_ or gold_spot(img(hm))
                for l in faces(g,mi):g.data.uv_layers[0].data[l].uv=spot_
                g.data.materials[mi]=hm
for m in old_gm:bpy.data.materials.remove(m)           # its name must be free: materials are joined by name below
src_img={base(m.name):img(m).name for o in gown for m in o.data.materials if base(m.name) in('gown_main','gown_trim') and img(m)}
for nm in {base(m.name) for o in ms for m in o.data.materials}:
    I={img(m).name.split('.')[0] for o in ms for m in o.data.materials if base(m.name)==nm and img(m)}
    if len(I)>1:W(f'material {nm} has several images {I}; only one survives')
if gown and '--no-occlusion' not in ARGS:
    hem,rep=occlude.run(bpy.data.objects['Body'],bpy.data.objects['Tights'],bpy.data.objects['UnderSlip'],gown,head,bake_gown=False if OJ.get('occlusionBaked') else None,hem=SC.get('HEM',OJ.get('hem')),tights_a=SC.num('TIGHTS','alpha',0),wide=SC.STYLED);print('OCCLUSION hem',hem and round(hem,3),'mean before, after, vertices below .5, all:',rep)
else:hem=None
# ---- carry the face's under-chin occlusion (G) across the neck joint and fade it out down the neck
fc=next((o for o in head if NL.get(o.name,(0,0))[1]==32 and o.data.color_attributes),None);bd=bpy.data.objects['Body']
if fc and fc.data.color_attributes.active_color.domain=='POINT':
    ca=fc.data.color_attributes.active_color;G={}
    for v in fc.data.vertices:
        q,i,d=kd.find(v.co)
        if d<2e-4:G[i]=min(G.get(i,1),ca.data[v.index].color_srgb[1] if ca.data_type=='BYTE_COLOR' else ca.data[v.index].color[1])
    cb=bd.data.color_attributes['Col']
    for v in bd.data.vertices:
        if 1.285<v.co.z and abs(v.co.x)<.06:
            t=(math.atan2(v.co.x/.032,-(v.co.y-.010)/.035)/(2*math.pi)*32)%32;i=int(t);g_=G[i%32]*(1-t+i)+G[(i+1)%32]*(t-i);f=max(0,min(1,(v.co.z-1.285)/.060));f=f*f*(3-2*f);c=list(cb.data[v.index].color);c[1]=c[1]*(1-f)+g_*f;cb.data[v.index].color=c
    print('neck light from',fc.name,'lowest G',round(min(G.values()),2))
# ---- shader settings that belong to the character, unless the part already says something else
EXTRA=dict(face=dict(soft_slide=.004,soft_lid=.45),iris=dict(soft_depth=.05,soft_lid=.45))
for m in bpy.data.materials:
    for k,v in EXTRA.get(base(m.name),{}).items():
        if k not in m.keys():m[k]=v
    if base(m.name)=='hair' and str(m.get('soft_shade','')).lower()=='#f5dcd8':del m['soft_shade'];print('old hair shade tint removed')
# ---- one material per name, then split and join by material
for m in list(bpy.data.materials):
    b=base(m.name)
    if b!=m.name and bpy.data.materials.get(b):m.user_remap(bpy.data.materials[b])
def sel(obs):
    for o in sc.objects:o.select_set(False)
    for o in obs:o.hide_set(False);o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
parts=[]
for o in ms:
    used={p.material_index for p in o.data.polygons}
    if len(used)>1:
        before=set(sc.objects);sel([o]);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='MATERIAL');bpy.ops.object.mode_set(mode='OBJECT');parts+=[o]+[x for x in sc.objects if x not in before]
    else:parts.append(o)
by=collections.OrderedDict()
for o in parts:
    if not o.data.polygons:bpy.data.objects.remove(o);continue
    i=o.data.polygons[0].material_index;mt=o.data.materials[i] if i<len(o.data.materials) else None
    nm=base(mt.name) if mt else 'skin';by.setdefault(nm,[]).append(o);o.data.materials.clear();o.data.materials.append(mt or bpy.data.materials['skin']);o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
final=[]
for nm,obs in by.items():
    for o in obs:                     # consistent UV name, drop empty morphs
        for i,l in enumerate(o.data.uv_layers):l.name='UVMap' if i==0 else f'UV{i}'
        sk=o.data.shape_keys
        if sk:
            b=np.empty(len(o.data.vertices)*3);sk.key_blocks[0].data.foreach_get('co',b)
            for k in list(sk.key_blocks)[1:]:
                x=np.empty_like(b);k.data.foreach_get('co',x);k.value=0
                if abs(x-b).max()<1e-5:o.shape_key_remove(k)
            if len(sk.key_blocks)==1:o.shape_key_clear()
    cn=[next((c for c in o.data.color_attributes),None) for o in obs]     # vertex colour: same name, white where a part has none
    if any(cn):
        for o,c in zip(obs,cn):
            if c is None:
                c=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');c.data.foreach_set('color',[1.,1.,0.,1.]*len(c.data))
            c=o.data.color_attributes.active_color or next(iter(o.data.color_attributes));c.name='Col';[o.data.color_attributes.remove(x) for x in list(o.data.color_attributes) if x.name!='Col'];c=o.data.color_attributes['Col'];o.data.color_attributes.active_color=c;o.data.color_attributes.render_color_index=0
    obs.sort(key=lambda o:-(len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0));want={k.name for o in obs if o.data.shape_keys for k in o.data.shape_keys.key_blocks}
    nv=sum(len(o.data.vertices) for o in obs)
    if len(obs)>1:sel(obs);bpy.ops.object.join()
    o=obs[0];o.name=o.data.name=nm
    if o.data.materials[0].name!=nm:
        x=bpy.data.materials.get(nm)
        if x:x.name='_old'
        o.data.materials[0].name=nm
    got={k.name for k in o.data.shape_keys.key_blocks} if o.data.shape_keys else set()
    if want!=got or nv!=len(o.data.vertices):raise SystemExit(f'join lost data on {nm}: {want^got} {nv} {len(o.data.vertices)}')
    o.parent=arm;o.matrix_parent_inverse=Matrix();[o.modifiers.remove(m) for m in list(o.modifiers)];o.modifiers.new('Armature','ARMATURE').object=arm;final.append(o)
# ---- the head's skin starts from the same colour factor as the body (the app recolours both)
def bc(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']
if 'skin_face' in by:cfg_skin=list(bc(bpy.data.materials['skin']).default_value)
else:cfg_skin=None
# ---- unused secondary bones
use=set()
for o in final:
    gi={g.index:g.name for g in o.vertex_groups}
    for v in o.data.vertices:use.update(gi[g.group] for g in v.groups if g.weight>0)
drop=[b.name for b in arm.data.bones if b.name.startswith(('hair_','skirt_','bust_','sleeve_','cape_','prop_')) and not({b.name}|{c.name for c in b.children_recursive})&use]
bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT');[arm.data.edit_bones.remove(arm.data.edit_bones[b]) for b in drop];bpy.ops.object.mode_set(mode='OBJECT')
delta=poses.export(arm)
for pb in arm.pose.bones:pb.matrix_basis=Matrix()
arm.data.pose_position='REST'
for im in bpy.data.images:
    if max(im.size)>2048:W(f'image {im.name} {tuple(im.size)} scaled to 2048');f=2048/max(im.size);im.scale(int(im.size[0]*f),int(im.size[1]*f))
OUT=next((a[6:] for a in ARGS if a.startswith('--out=')),HERE+'/princess');raw=OUT+'_raw.glb'
for nm,i in src_img.items():
    assert img(bpy.data.materials[nm]).name==i,f'{nm} lost the picture of the outfit: {img(bpy.data.materials[nm]).name} instead of {i}'
bpy.ops.export_scene.gltf(filepath=raw,export_format='GLB',export_yup=True,export_apply=False,export_skins=True,export_def_bones=False,export_influence_nb=4,export_morph=True,export_morph_normal=False,export_morph_tangent=False,export_animations=False,export_image_format='AUTO',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_extras=True,export_cameras=False,export_lights=False,export_rest_position_armature=True)
exp=dict(meshes={o.name:dict(tris=sum(len(p.vertices)-2 for p in o.data.polygons),morphs=sorted(k.name for k in o.data.shape_keys.key_blocks[1:]) if o.data.shape_keys else []) for o in final},bones=len(arm.data.bones))
# ---- runtime config
def chain(b):
    c=[b.name]
    while b.children:b=b.children[0];c.append(b.name)
    return c
def kind(n):return n.split('_')[0]
springs=[dict(name=b.name,kind=kind(b.name),bones=chain(b)) for b in arm.data.bones if kind(b.name) in('hair','skirt','bust') and(not b.parent or kind(b.parent.name)!=kind(b.name))]
M=json.load(open(ROOT+'/measures.json'));
FIG=figure.figure_data(M)
_c=SC.get('COLOURS',{});STYLE_COL={k:v for k,v in _c.items() if k!='tip'}|({'skin_face':_c['skin']} if 'skin' in _c and 'skin_face' not in _c else {})
cfg=dict(version=5,colours=dict(skin='#fff0e8',skin_face='#fff0e8',gown_main='#CCCAFC')|{k:v for k,v in OJ.get('colours',{}).items() if k in('gown_main','gown_trim')}|STYLE_COL,height=M['crown'],defaults=figure.DEFAULTS,morphMap=figure.MORPHMAP,
 expressions=dict(normal={},wink=dict(blink_L=1,smile=.5),smile=dict(joy=1),blink=dict(blink_L=1,blink_R=1)),
 figure=FIG,
 vertexColor=dict(attribute='COLOR_0',channels='R line width, G occlusion (1 open), B gloss or brow, A flags (fringe, tights, highlight layer)',meshes=[o.name for o in final if len(o.data.color_attributes)]),springs=springs,poses={},recommendedPose=SC.get('POSE','idle'),hem=hem and round(hem,3),meshes=exp['meshes'])
for t in SRC:cfg[t]=side_json(t)
_own={c['bones'][0]:c for p_ in('hair','outfit') for c in cfg.get(p_,{}).get('springs',{}).get('chains',[]) if c.get('bones')}      # movement settings of single chains, where the game reads them
for s_ in springs:s_.update({k:v for k,v in _own.get(s_['bones'][0],{}).items() if k in('group','frequency','damping','limit','inward','breeze','facing')})
if SC.STYLED:
    A=SC.get('APP',{});tip=SC.get('COLOURS',{}).get('tip') or next((str(m['soft_tip']) for m in bpy.data.materials if m.name=='hair' and 'soft_tip' in m.keys()),None);low=lambda c:c.lower() if c else c
    cfg['app']=dict(colours={a:low(c) for a,c in dict(skin=cfg['colours']['skin'],eyes=_c.get('iris'),hair=_c.get('hair'),tip=tip,dress=cfg['colours']['gown_main']).items() if c},lids={'soft':'round'}.get(SC.num('FACE','eye','round'),SC.num('FACE','eye','round')),glint='clear')|A
    if SC.get('NORMAL'):cfg['expressions']['normal']=SC.get('NORMAL')
    for k in('reach','drape'):
        if SC.get(k.upper()):cfg[k]=SC.get(k.upper())
    for k,p in cfg['app'].get('poses',{}).items():
        if k not in delta:W(f'app.poses names {k}, which pose.py does not have')
    if next(iter(cfg['app'].get('poses',{})),cfg['recommendedPose'])!=cfg['recommendedPose']:W('the first of app.poses must be POSE')
json.dump(dict(cfg=cfg,delta=delta,expect=exp,warn=warn,skin=cfg_skin),open(HERE+'/.assemble.json','w'))
r=subprocess.run(['node',HERE+'/pack.mjs',raw,OUT+'.glb',HERE+'/.assemble.json',OUT+'.json']+(['--no-compress'] if '--no-compress' in ARGS else []),capture_output=True,text=True);print(r.stdout,r.stderr[-3000:])
if r.returncode:sys.exit(1)
