"""Body: design.py + deform.py + hands/hands.blend (scaled 0.79, slimmer fingers, curled rest pose) -> body.blend, measures.json."""
from common import *
sys.path.insert(0,ROOT)
import numpy as np,json,math,bmesh
from mathutils import Vector
from design import *
import deform
fresh();sc=bpy.context.scene;rad=math.radians
# ---------------------------------------------------------------- surface tools
def grad(sdf,v,e=4e-4):G=np.stack([(sdf(v+e*a)-sdf(v-e*a))/(2*e) for a in np.eye(3)],1);return G/np.maximum(np.linalg.norm(G,axis=1),.3)[:,None]
def adj(fs,n):
    nb=[set() for _ in range(n)]
    for f in fs:
        for i in range(len(f)):nb[f[i]].add(f[i-1]);nb[f[i-1]].add(f[i])
    m=max(map(len,nb));return np.array([(list(s)+[i]*m)[:m] for i,s in enumerate(nb)]),np.array([len(s) for s in nb])[:,None]
def relax(sdf,v,fs,fixed,its,amt=.5,plane=None):
    A,c=adj(fs,len(v));m=A.shape[1];mv=(~fixed)[:,None]
    for _ in range(its):
        t=(v[A].sum(1)-v*(m-c))/c-v;G=grad(sdf,v);t-=G*(t*G).sum(1)[:,None];v=v+t*amt*mv
        for _ in range(2):G=grad(sdf,v);v=v-G*np.clip(sdf(v),-.02,.02)[:,None]*mv
        if plane is not None:v[plane,0]=0
    return v
# ================================================================ Body: 32 columns from the neck loop down, a 4 x 4 armhole each side, 16 column arms to the wrist loop
C=32;verts=[];faces=[]
def V(p):verts.append(np.array(p,float));return len(verts)-1
ROWS=[(.032,1.345,-.025,1.345,.045,1.345),(.0325,1.331,-.025,1.328,.046,1.332),(.036,1.317,-.024,1.309,.048,1.319),(.048,1.306,-.026,1.294,.053,1.307),(.060,1.296,-.031,1.282,.058,1.296),(.080,1.286,-.038,1.268,.063,1.283),
 (.098,1.275,-.046,1.254,.067,1.270),(.110,1.260,-.053,1.241,.070,1.256),(.112,1.240,-.060,1.228,.071,1.241),(.108,1.220,-.068,1.214,.071,1.225),(.101,1.202,-.078,1.199,.071,1.206),(.101,1.183,-.088,1.183,.070,1.185),(.100,1.160,-.095,1.160,.068,1.160),(.097,1.135,-.092,1.135,.065,1.135)]
g=[]
for i,(a,zs,yf,zf,yb,zb) in enumerate(ROWS):
    r=[]
    for j in range(C):
        t=2*math.pi*j/C;s,co=math.sin(t),math.cos(t);hole=6<i<10 and(6<j<10 or 22<j<26);r.append(None if hole else V((a*s,(yf+yb)/2-co*(yb-yf)/2,zs*s*s+(zf if co>0 else zb)*co*co)))
    g.append(r)
for i in range(len(ROWS)-1):
    for j in range(C):
        k=(j+1)%C
        if not(6<=i<10 and(6<=j<10 or 22<=j<26)):faces.append((g[i][j],g[i+1][j],g[i+1][k],g[i][k]))
d2=unit(WR-EL);STA=[.030,.055,.085,.35*UP+.02,.56*UP,.72*UP,.82*UP,.89*UP,.95*UP,UP,UP+.06*FO,UP+.13*FO,UP+.22*FO,UP+.34*FO,UP+.48*FO,UP+.63*FO,UP+.78*FO,UP+.91*FO,A_]
def armring(s,side):
    w=ss(-.05,.05,s-UP);c=(SH+AD*s)*(1-w)+(EL+d2*(s-UP))*w;d=unit(AD*(1-w)+d2*w);top=unit(np.cross([0,-1,0],d));top=top if top[2]>0 else -top;fr=unit(np.cross(d,top));fr=fr if fr[1]<0 else -fr
    if s==A_:c,d=WR,d2
    a=2*math.pi*np.arange(16)/16;ru,rv=(float(cubic(s,ARMR[:,0],ARMR[:,i])) for i in(1,2));return (c+np.outer(np.cos(a)*rv,top)+np.outer(np.sin(a)*ru,fr))*[side,1,1]
wl=[]
for side in(1,-1):
    c0=8 if side==1 else 24;f=lambda k:(c0-side*k)%C;loop=[g[6][f(0)],g[6][f(1)],g[6][f(2)],g[7][f(2)],g[8][f(2)],g[9][f(2)],g[10][f(2)],g[10][f(1)],g[10][f(0)],g[10][f(-1)],g[10][f(-2)],g[9][f(-2)],g[8][f(-2)],g[7][f(-2)],g[6][f(-2)],g[6][f(-1)]]
    for s in STA:
        cur=[V(p) for p in armring(s,side)]
        for k in range(16):q=(loop[k],loop[(k+1)%16],cur[(k+1)%16],cur[k]);faces.append(q if side==1 else q[::-1])
        loop=cur
    wl.append(loop)
v=np.array(verts);nl=g[0];v[nl]=neckloop(32,1.345);fx=np.zeros(len(v),bool)
for r in[nl]+wl:fx[r]=True
for j,i in enumerate(g[-1]):t=2*math.pi*j/C;R_,cy=torso_R(np.array([math.sin(t)]),np.array([-math.cos(t)]),np.array([1.135]));v[i]=[math.sin(t)*R_[0],cy[0]-math.cos(t)*R_[0],1.135];fx[i]=True
keep=np.zeros(len(v),bool);keep[[i for r in range(len(verts)-1) for i in()]]=True
v=relax(upper_sdf,v,faces,fx,24,.45);bodyv,bodyf=v,faces
# ================================================================ Tights: two 20 column legs from under the slip to the toes; feet rings swing from level to upright
verts=[];faces=[];LC=20;ang=np.radians(-360*2/LC+360/LC*np.arange(LC))
LR=[(z,None,0) for z in(.715,.675,.630,.580,.540,.510,.487,.468,.452,.438,.423,.406,.386,.362,.336,.308,.280,.252,.225,.198,.170,.142,.118)]
FR=[(.017,.099,6),(.015,.088,16),(.012,.079,27),(.007,.070,38),(.000,.062,50),(-.010,.054,62),(-.024,.047,74),(-.042,.040,83),(-.062,.034,87),(-.084,.029,90),(-.101,.025,90),(-.115,.023,90),(-.125,.022,90),(-.131,.0215,90)]
for side in(1,-1):
    prev=None
    for rr in LR+FR:
        if rr[1] is None:z=rr[0];_,cx,cy=[float(q[0]) for q in leg_at(np.array([z]))];c=np.array([cx,cy,z]);p=0
        else:y,z,ph=rr;c=np.array([float(np.interp(y,[-.1,.02],[.0426,.0405])),y,z]);p=rad(ph)
        D=np.outer(np.cos(ang),[0,-math.cos(p),math.sin(p)])+np.outer(np.sin(ang),[1,0,0]);tt=np.linspace(0,.11,221);X=(c+D[:,None]*tt[None,:,None]).reshape(-1,3);F=lower_sdf(X).reshape(LC,-1);F=np.where(X[:,0].reshape(LC,-1)<.0015,1,F)
        hit=np.argmax(F>0,1);i0=np.maximum(hit-1,0);f0=F[np.arange(LC),i0];f1=F[np.arange(LC),hit];t_=tt[i0]+tt[1]*np.clip(-f0/(f1-f0+1e-12),0,1);cur=[V(q) for q in(c+D*t_[:,None])*[side,1,1]]
        for k in range(LC if prev else 0):q=(prev[k],cur[k],cur[(k+1)%LC],prev[(k+1)%LC]);faces.append(q if side==1 else q[::-1])
        prev=cur
    t=V(np.mean([verts[i] for i in prev],0)+[0,-.0025,0])
    for k in range(LC):q=(prev[k],t,prev[(k+1)%LC]);faces.append(q if side==1 else q[::-1])
tv,tf=np.array(verts),faces
# ---- UnderSlip: plain opaque tube from the waist to the upper thigh, always kept under the skirt
UN=32;t=2*math.pi*np.arange(UN)/UN;uz=np.linspace(.992,.655,9);uv_=[]
for z in uz:a,f,k=(float(cubic(z,UNDER[:,0],UNDER[:,q])) for q in(1,2,3));cy,d=(f+k)/2,(k-f)/2;R_=((np.abs(np.sin(t))/a)**2.2+(np.abs(np.cos(t))/d)**2.2)**(-1/2.2);uv_+=np.column_stack([np.sin(t)*R_,cy-np.cos(t)*R_,np.full(UN,z)]).tolist()
uf=[(i*UN+j,(i+1)*UN+j,(i+1)*UN+(j+1)%UN,i*UN+(j+1)%UN) for i in range(8) for j in range(UN)]
# ---- Slip: opaque white camisole, a stand-in that the outfit replaces
SN=32;sz=np.linspace(1.212,.975,11);t=2*math.pi*np.arange(SN)/SN;sv=[];sf=[]
for z in sz:R_,cy=torso_R(np.sin(t),-np.cos(t),np.full(SN,z));R_=R_+.0035;sv+=np.column_stack([np.sin(t)*R_,cy-np.cos(t)*R_,np.full(SN,z)]).tolist()
sf=[(i*SN+j,(i+1)*SN+j,(i+1)*SN+(j+1)%SN,i*SN+(j+1)%SN) for i in range(10) for j in range(SN)]
# ================================================================ skeleton, with the finger bones of the hands
J={k:np.array(q,float) for k,q in JOINTS.items()};PA=dict(PARENT);T={k:np.array(q,float) for k,q in TAIL.items()};ZA={}
y_=d2;z_=unit(np.cross([0,-1,0],y_));z_=z_ if z_[2]>0 else -z_;z_=unit(z_-y_*(z_@y_));M_=np.column_stack([np.cross(y_,z_),y_,z_])*WS;O_=WR
with bpy.data.libraries.load(ROOT+'/hands/hands.blend',link=False) as(a,b):b.objects=[o for o in a.objects if o in('left_hand','left_rig','right_hand')]
HAND={o.name:o for o in b.objects}
# ---- bend the library hand into our rest shape: thinner fingers, then a soft curl, before anything is attached to it
from mathutils import Matrix,Quaternion
LR_=HAND['left_rig'].data.bones;FR_=finger_rest();HP_={}
def curlq(b):c,s=FR_.get(b,(0,0));return Quaternion((0,0,1),rad(-s))@Quaternion((1,0,0),rad(-c))
def hp(b):
    if b.name not in HP_:HP_[b.name]=(hp(b.parent)@b.parent.matrix_local.inverted()@b.matrix_local if b.parent else b.matrix_local.copy())@curlq(b.name).to_matrix().to_4x4()
    return HP_[b.name]
HT_={b.name:np.array(hp(b)@b.matrix_local.inverted()) for b in LR_}
def handshape(o,mir):
    q=np.array([v.co[:] for v in o.data.vertices])*mir;gn={g.index:g.name.replace('right','left') for g in o.vertex_groups};r=q.copy()
    for i,v in enumerate(o.data.vertices):
        W_=[(gn[g.group],g.weight) for g in v.groups if gn[g.group] in LR_];t=sum(w for _,w in W_);d=np.zeros(3)
        for n,w in W_:
            if n!='leftHand':
                b=LR_[n];h,e=np.array(b.head_local),np.array(b.tail_local);ax=e-h;f=float(np.clip((q[i]-h)@ax/(ax@ax),0,1));k=.75 if n.endswith('Distal') else .45 if n.endswith('Intermediate') or n=='leftThumbProximal' else 0;d-=(q[i]-h-ax*f)*(1-(SLIM[0]+(SLIM[1]-SLIM[0])*min(1,k+f*.35)))*w/t
        p=np.append(q[i]+d,1);r[i]=sum(w*(HT_[n]@p) for n,w in W_)[:3]/t
    return r
for x in HAND['left_rig'].data.bones:
    mt=np.array(hp(x));J[x.name]=O_+M_@mt[:3,3];T[x.name]=O_+M_@(mt[:3,3]+mt[:3,1]*x.length);ZA[x.name]=M_@mt[:3,2]
    if x.parent:PA[x.name]=x.parent.name
J['bust_left']=np.array([.042,-.040,Z_BUST]);PA['bust_left']='upperChest';T['bust_left']=np.array([.048,-.092,Z_BUST])
for d_ in(J,T,ZA):
    for k in[k for k in d_ if 'left' in k]:d_[k.replace('left','right')]=d_[k]*[-1,1,1]
for k in[k for k in PA if 'left' in k]:PA[k.replace('left','right')]=PA[k].replace('left','right')
NEXT=dict(hips='spine',spine='chest',chest='upperChest',upperChest='neck',neck='head')
for s in('left','right'):
    for a,b in(('Shoulder','UpperArm'),('UpperArm','LowerArm'),('LowerArm','Hand'),('UpperLeg','LowerLeg'),('LowerLeg','Foot'),('Foot','Toes')):NEXT[s+a]=s+b
arm=bpy.data.objects.new('Armature',bpy.data.armatures.new('Armature'));sc.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT');order=[];todo=list(J)
while todo:
    for b in list(todo):
        if PA[b] is None or PA[b] in order:order.append(b);todo.remove(b)
for b in order:
    e=arm.data.edit_bones.new(b);e.head=Vector(J[b]);e.tail=Vector(J[NEXT[b]] if b in NEXT else T[b]);e.parent=arm.data.edit_bones.get(PA[b]) if PA[b] else None
    e.align_roll(Vector(ZA[b]) if b in ZA else Vector((0,-1,0)) if abs(unit(np.array(e.tail-e.head))[1])<.9 else Vector((0,0,1)))
bpy.ops.object.mode_set(mode='OBJECT');ix={b:i for i,b in enumerate(order)}
# ================================================================ weights: rules along each limb, then diffusion over the surface
def torso_w(Q):
    W=np.zeros((len(Q),len(order)));z=Q[:,2];ks=['hips','spine','chest','upperChest'];zz=[J[k][2] for k in ks]
    for k,b in enumerate(ks):hi=ss(zz[k+1]-.04,zz[k+1]+.04,z) if k<3 else 0;lw=ss(zz[k]-.04,zz[k]+.04,z) if k else 1;W[:,ix[b]]=lw*(1-hi)
    for s,sg in(('left',1),('right',-1)):b=.35*np.exp(-(((Q-[sg*.045,-.092,Z_BUST])/[.045,.05,.045])**2).sum(1));W*=(1-b)[:,None];W[:,ix['bust_'+s]]+=b
    return W
def upper_w(Q):
    W=torso_w(Q);z=Q[:,2];nk=ss(1.276,1.330,z)*ss(.080,.045,np.abs(Q[:,0]));W*=(1-nk)[:,None];W[:,ix['neck']]+=nk
    for s,sg in(('left',1),('right',-1)):
        q=Q*[sg,1,1];side=ss(0,.02,q[:,0]);sd,_,_,o=arm_coords(q);r=np.linalg.norm(o,axis=1);sw=ss(.03,.10,q[:,0])*ss(1.20,1.265,z)*.7*side*(1-nk);W*=(1-sw)[:,None];W[:,ix[s+'Shoulder']]+=sw
        aw=ss(-.024,.045,sd)*ss(.075,.045,r)*side*np.maximum(ss(.096,.118,q[:,0]),ss(1.200,1.230,z));W*=(1-aw)[:,None];e=ss(UP-.078,UP+.078,sd);h_=ss(A_-.045,A_+.03,sd);W[:,ix[s+'UpperArm']]+=aw*(1-e);W[:,ix[s+'LowerArm']]+=aw*e*(1-h_);W[:,ix[s+'Hand']]+=aw*e*h_
    return W
def lower_w(Q,wide=.002):
    W=torso_w(Q);z=Q[:,2];lg=ss(Z_HIPS+.035,Z_CROTCH-.045,z);lf=ss(-wide,wide,Q[:,0]);kn=ss(Z_KNEE+.055,Z_KNEE-.055,z);an=ss(.120,.070,z);to=ss(-.060,-.108,Q[:,1])*an;W*=(1-lg)[:,None]
    for s,f in(('left',lf),('right',1-lf)):
        for b,w in(('UpperLeg',1-kn),('LowerLeg',kn*(1-an)),('Foot',an*(1-to)),('Toes',an*to)):W[:,ix[s+b]]+=lg*f*w
    return W
def diffuse(W,fs,lock,n):
    A,c=adj(fs,len(W));m=A.shape[1]
    for _ in range(n):W=np.where(lock[:,None],W,W*.5+(W[A].sum(1)-W*(m-c))/c*.5)
    return W/W.sum(1,keepdims=True)
W=upper_w(bodyv);lock=np.zeros(len(bodyv),bool);lock[nl]=True;W[nl]=0;W[nl,ix['neck']]=1;WRISTW=.5
for r,s in zip(wl,('left','right')):lock[r]=True;W[r]=0;W[r,ix[s+'LowerArm']]=1-WRISTW;W[r,ix[s+'Hand']]=WRISTW
W=diffuse(W,bodyf,lock,6);TW=diffuse(lower_w(tv),tf,np.zeros(len(tv),bool),5)
def mesh(nm,v,f):
    m=bpy.data.meshes.new(nm);m.from_pydata(np.asarray(v).tolist(),[],[tuple(int(i) for i in q) for q in f]);m.update();o=bpy.data.objects.new(nm,m);sc.collection.objects.link(o);m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));o.parent=arm;o.modifiers.new('Armature','ARMATURE').object=arm;return o
def setw(o,W):
    for b in order:o.vertex_groups.new(name=b)
    for i,w in enumerate(W):
        t=np.argsort(-w)[:4];s=w[t].sum();[o.vertex_groups[order[j]].add([i],float(w[j]/s),'REPLACE') for j in t if w[j]/s>.004]
body=mesh('Body',bodyv,bodyf);setw(body,W);tights=mesh('Tights',tv,tf);setw(tights,TW);under=mesh('UnderSlip',uv_,uf);setw(under,diffuse(lower_w(np.array(uv_),.09),uf,np.zeros(len(uv_),bool),4));slip=mesh('Slip',sv,sf);setw(slip,torso_w(np.array(sv)))
# ---- egg as head stand-in
ev=[];n1,n2=14,24
for i in range(n1+1):
    for j in range(n2):p,q=math.pi*i/n1,2*math.pi*j/n2;z=math.cos(p);w=math.sin(p)*(1+.12*z);ev.append((.092*w*math.sin(q),-.004-.100*w*math.cos(q),1.4925+.1275*z))
ef=[(i*n2+j,(i+1)*n2+j,(i+1)*n2+(j+1)%n2,i*n2+(j+1)%n2) for i in range(n1) for j in range(n2)];n0=len(ev);ev+=neckloop(32,1.345).tolist()+neckloop(32,1.400).tolist();ef+=[(n0+32+k,n0+k,n0+(k+1)%32,n0+32+(k+1)%32) for k in range(32)]
ph=mesh('HeadPlaceholder',ev,ef);PW=np.zeros((len(ev),len(order)));PW[:,ix['head']]=1;PW[n0:n0+32]=0;PW[n0:n0+32,ix['neck']]=1;setw(ph,PW)
# ---- materials
srgb=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5))
def mat(nm,c,r):
    m=bpy.data.materials.new(nm);m.use_nodes=True;b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*srgb(c),1);b.inputs['Roughness'].default_value=r;m.diffuse_color=(*srgb(c),1);m.use_backface_culling=True;return m
for m_ in list(bpy.data.materials):m_.name='_old_'+m_.name
skin=mat('skin','#fff0e8',.6);white=mat('tights','#ffffff',.75);sl=mat('slip','#fbf8ff',.75)
for o,m in((body,skin),(ph,skin),(tights,white),(under,white),(slip,sl)):o.data.materials.append(m)
# ---- hands, welded at the wrist loops
parts=[body]
for side,s in((1,'left'),(-1,'right')):
    o=HAND[s+'_hand'];m=o.data.copy();mir=np.array([side,1,1]);loc=handshape(o,mir);m.vertices.foreach_set('co',((O_+loc@M_.T)*mir).ravel());o2=bpy.data.objects.new(s+'_h',m);sc.collection.objects.link(o2)
    for g_ in o.vertex_groups:o2.vertex_groups.new(name=g_.name) if g_.name not in o2.vertex_groups else None
    la=o2.vertex_groups.new(name=s+'LowerArm');hg=o2.vertex_groups[s+'Hand']
    for i,q in enumerate(loc):
        f=float(WRISTW*(1-ss(0,.026,q[1])))
        if f>0:hg.add([i],1-f,'REPLACE');la.add([i],f,'REPLACE')
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));m.materials.clear();m.materials.append(skin);m.polygons.foreach_set('material_index',[0]*len(m.polygons));parts.append(o2)
dom=parts[1].data.color_attributes['Col'];ca=body.data.color_attributes.new('Col',dom.data_type,dom.domain);ca.data.foreach_set('color',[1.]*4*len(ca.data))
for x in sc.objects:x.select_set(x in parts)
bpy.context.view_layer.objects.active=body;bpy.ops.object.join();bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table();W0=[bm.verts[i] for r in wl for i in r];S0=set(W0);mp={}
for q in bm.verts:
    if q not in S0:
        w=min(W0,key=lambda w:(w.co-q.co).length)
        if (w.co-q.co).length<2e-4:mp[q]=w
print('wrist weld',len(mp),'of 32');assert len(mp)==32;bmesh.ops.weld_verts(bm,targetmap=mp);bm.to_mesh(body.data);bm.free()
# ---------------------------------------------------------------- colour: each vertex points into a small smooth swatch; vertex colour = R line, G light, B gloss for the shared look
def swatch(nm,ca,cb,base=(1,1,1)):
    """u = amount of tint a, v = amount of tint b"""
    n=64;g=np.linspace(0,1,n);U,Vv=np.meshgrid(g,g);c=np.array(base)*(1-U[...,None]*(1-np.array(ca)))*(1-Vv[...,None]*(1-np.array(cb)));im=bpy.data.images.new(nm,n,n);im.colorspace_settings.name='sRGB';im.pixels.foreach_set(np.concatenate([c,np.ones((n,n,1))],2).astype(np.float32).ravel());im.filepath_raw=ROOT+f'/tex/{nm}.png';im.file_format='PNG';os.makedirs(ROOT+'/tex',exist_ok=True);im.save();im.pack();return im
def use(m,im,col):
    t=m.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');n=t.nodes.new('ShaderNodeTexImage');n.image=im;x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*srgb(col),1);t.links.new(n.outputs[0],x.inputs[6]);t.links.new(x.outputs[2],b.inputs['Base Color'])
def setcol(o,a,b,line,light,alpha=1):
    m=o.data;n=len(m.vertices)
    for c in list(m.color_attributes):m.color_attributes.remove(c)
    for u in list(m.uv_layers):m.uv_layers.remove(u)
    lv=np.empty(len(m.loops),int);m.loops.foreach_get('vertex_index',lv);uv=np.column_stack([a,b])*(62/64)+1/64;m.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[lv].ravel());c=m.color_attributes.new('Col','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.column_stack([np.ones(n)*line,np.ones(n)*light,np.zeros(n),np.ones(n)*alpha]).ravel());m.color_attributes.active_color=c
q=np.array([x.co[:] for x in body.data.vertices]);old=body.data.color_attributes['Col'];oc=np.empty(len(old.data)*4);old.data.foreach_get('color',oc);oc=oc.reshape(-1,4)
if old.domain=='CORNER':lv=np.empty(len(body.data.loops),int);body.data.loops.foreach_get('vertex_index',lv);t_=np.ones((len(q),4));t_[lv]=oc;oc=t_
nail=1-oc[:,1];nail=np.clip(nail/max(nail.max(),1e-6),0,1)*(oc[:,1]<.93);tn=np.zeros(len(q));fing=np.zeros(len(q))
for s in('left','right'):
    for f_ in('Thumb','Index','Middle','Ring','Little'):
        tn=np.maximum(tn,.8*np.exp(-(np.linalg.norm(q-T[s+f_+'Distal'],axis=1)/.014)**2));kn_='Proximal' if f_!='Thumb' else 'Proximal';tn=np.maximum(tn,.35*np.exp(-(np.linalg.norm(q-J[s+f_+kn_],axis=1)/.010)**2))
    tn=np.maximum(tn,.55*np.exp(-(np.linalg.norm(q-(J[s+'LowerArm']+[0,.024,0]),axis=1)/.028)**2));tn=np.maximum(tn,.35*np.exp(-(((q-J[s+'UpperArm'])/[.04,.05,.04])**2).sum(1)));fing=np.maximum(fing,ss(.05,.09,np.linalg.norm(q-J[s+'Hand'],axis=1))*ss(.22,.18,np.linalg.norm(q-J[s+'MiddleProximal'],axis=1)))
chin=ss(1.300,1.345,q[:,2])*ss(.045,.030,np.abs(q[:,0]))*ss(.030,-.010,q[:,1])
# light (G): under the jaw and in the armpits; the assembler adds what the collar, sleeves and hem really hide
pit=np.zeros(len(q))
for s in('left','right'):pit=np.maximum(pit,np.exp(-(((q-(J[s+'UpperArm']+[(.012 if s=='left' else -.012)*-1,0,-.050]))/[.030,.034,.030])**2).sum(1)))
setcol(body,tn*.8,nail,1-.25*fing,1-np.maximum(.55*chin,.5*pit));setcol(ph,np.zeros(len(ph.data.vertices)),np.zeros(len(ph.data.vertices)),1,1)
use(skin,swatch('skin_swatch',(1,.865,.855),(1,.70,.74)),'#fff0e8')
x,y,z=tv.T;ax=np.abs(x);r_,cx,cy=leg_at(np.clip(z,.1,.82));out_=np.sign(x)*(x-np.sign(x)*cx)/r_;calf=ss(.2,1,(y-cy)/r_);fr=ss(.0,-.9,(y-cy)/r_);leg_=ss(.10,.13,z)
# soft shade down both sides of each leg: lavender inside, pink outside; a faint blush on the knee with a soft shade under it
side_in=ss(-.25,-1.0,out_);side_out=ss(.35,1.0,out_);lav=np.clip(.55*side_in+.22*side_out+.14*calf+.22*np.exp(-((z-(Z_KNEE-.034))/.011)**2-(out_/.60)**2)*fr,0,1)
pk=np.clip(.30*side_in+.60*side_out+.42*np.exp(-((z-Z_KNEE-.004)/.022)**2-(out_/.55)**2)*fr+.12*(1-leg_),0,1)
setcol(under,np.full(len(uv_),.30),np.full(len(uv_),.08),1,.1,0)
setcol(tights,lav*.8,pk*.8,1,1-.9*ss(HEM-.05,HEM,z),0);use(white,swatch('tights_swatch',(.845,.825,.965),(1,.895,.915),(1,.995,1)),'#ffffff')
white['soft_kind']='cloth';white['soft_shade']='#d9cff2';white['soft_line']='#a596c4';sl['soft_kind']='cloth'
# ---------------------------------------------------------------- morphs, seam normals
for o in(body,tights,under,slip):deform.add_body_morphs(o)
N=[tuple(q.normal) for q in body.data.vertices]
for q in body.data.vertices:
    if abs(q.co.z-1.345)<1e-5 and abs(q.co.x)<.04:N[q.index]=tuple(unit([q.co.x/.032**2,(q.co.y-.010)/.035**2,0]))
body.data.normals_split_custom_set_from_vertices(N)
def circ(z):t=np.linspace(0,2*np.pi,181);R_,cy=torso_R(np.sin(t),-np.cos(t),np.full(181,z));p=np.column_stack([np.sin(t)*R_,np.cos(t)*R_]);return round(float(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()),3)
me=dict(joints={k:np.round(q,4).tolist() for k,q in J.items() if 'right' not in k},crown=S,chin=CHIN,bust=[Z_BUST,circ(Z_BUST)],waist=[Z_WAIST,circ(Z_WAIST)],hips=[Z_HIPS,circ(Z_HIPS)],tris={o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in(body,tights,under,slip,ph)})
json.dump(me,open(ROOT+'/measures.json','w'),indent=1);print('MEAS',{k:v for k,v in me.items() if k!='joints'});bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/body.blend',compress=True)
