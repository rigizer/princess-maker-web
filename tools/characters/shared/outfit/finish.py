# ------------------------------------------------------------------ mesh, materials, bones, morphs, hand-off json (run by build.py)
exec(compile(open(H+'/occlude.py').read(),'occlude.py','exec'))
FLAT_METAL=globals().get('FLAT_METAL','#F0BB55')
STYLE_='COVER' in globals()                                                # a style sets COVER and whatever else differs; the rest below is the princess
SP_=globals().get('SLEEVE_CHAINS') if STYLE_ else None;PROP_=sorted({g for w in W if w for g in w if g.startswith('prop_')})
use=np.zeros(len(V),bool)
for f_ in F:use[list(f_)]=True
ix=np.cumsum(use)-1;V=np.array(V)[use];N=unit(np.array(N)[use]);W=[w for w,k in zip(W,use) if k];C=[c for c,k in zip(C,use) if k];F=[[int(ix[i]) for i in f_] for f_ in F];n=len(V)
for o in list(bpy.data.objects):
    if o.type=='MESH':bpy.data.objects.remove(o)
me=bpy.data.meshes.new('outfit');me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F]);ob=bpy.data.objects.new('outfit',me);bpy.context.scene.collection.objects.link(ob)
def mat(nm,img,rgb,two):
    m=bpy.data.materials.get(nm);
    if m:m.name=nm+'_old'
    m=bpy.data.materials.new(nm);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];lin=[((c+.055)/1.055)**2.4 if c>.04045 else c/12.92 for c in rgb];b.inputs['Base Color'].default_value=(*lin,1);b.inputs['Roughness'].default_value=.8;m.use_backface_culling=not two
    if img:i=m.node_tree.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f'{H}/tex/{img}.png',check_existing=False);i.image.name=img;i.image.pack();m.node_tree.links.new(i.outputs[0],b.inputs['Base Color'])
    return m
hx=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
for m in(mat('gown_main','gown_main',(1,1,1),True),mat('gown_trim','gown_trim',(1,1,1),True),mat('metal','metal' if os.path.exists(H+'/tex/metal.png') else None,hx(FLAT_METAL),False)):me.materials.append(m)
me.polygons.foreach_set('material_index',np.array(MT,'i4'));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
ul=me.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',np.array([(x/P.TX,1-y/P.TX) for u in UV for x,y in u]).ravel())
ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.concatenate([np.array(C,float),np.ones((n,1))],1).ravel());me.color_attributes.active_color=ca;me.update()
bpy.context.view_layer.objects.active=ARM;ARM.hide_set(False);bpy.ops.object.mode_set(mode='EDIT');eb=ARM.data.edit_bones;inv=ARM.matrix_world.inverted();chains=[]
def chain(nm,pts,par):
    for i in range(len(pts)-1):
        b=eb.new(f'{nm}_{i+1}' if len(pts)>2 else nm);b.head=inv@Vector(pts[i]);b.tail=inv@Vector(pts[i+1]);b.parent=eb[par] if i==0 else eb[f'{nm}_{i}']
    chains.append((nm,[f'{nm}_{i+1}' for i in range(len(pts)-1)] if len(pts)>2 else [nm]))
if STYLE_:
    for nm_,(q,par) in (globals().get('CHAINS') or {}).items():chain(nm_,q,par)      # name -> ([points], parent bone)
    if 'CHAINS' not in globals():
        for c in range(NCH):p=c/NCH*2*PI;chain(f'skirt_{c}',[pol(p,z,float(SKIRT_R(p,z))) for z in globals().get('CHAIN_Z',(.955,.74,.50))],'hips')      # SKIRT_R(p,z): radius of the skirt
    for nm_,(q,par) in (SP_ or {}).items():chain(nm_,q,par)
    for nm_ in PROP_:
        sd_='left' if nm_.endswith('left') else 'right';M_=hand_frame(sd_);b=eb.new(nm_);b.head=inv@Vector(M_[:3,3]);b.tail=b.head+Vector(M_[:3,1])*.04;b.parent=eb[sd_+'Hand']
else:
    for c in range(NCH):
        p=c/NCH*2*PI;q=[pol(p,z,float(prof(np.array([p]),np.array([z]))[0])) for z in map(float,(Z(.955),Z(.74),Z(.50)))];chain(f'skirt_{c}',q,'hips')
    for s,nm in((1,'left'),(-1,'right')):
        J0,J1=JT[nm+'UpperArm'],JT[nm+'LowerArm'];ax=unit(J1-J0);ou=unit(np.array([s*1.,0,0])-ax*(ax[0]*s))
        for k,d in(('outer',1),('inner',-1)):chain(f'sleeve_{nm}_{k}',[J0+ax*(SLV[0]+.004)+ou*d*SLV[1],J0+ax*(SLV[0]+.044)+ou*d*(SLV[1]+.018)],nm+'UpperArm')
bpy.ops.object.mode_set(mode='OBJECT');names={b.name for b in ARM.data.bones}
for i,w in enumerate(W):
    for g,x in norm(w).items():
        assert g in names,g
        (ob.vertex_groups.get(g) or ob.vertex_groups.new(name=g)).add([i],float(x),'REPLACE')
ob.parent=ARM;ob.modifiers.new('Armature','ARMATURE').object=ARM;me.normals_split_custom_set_from_vertices(N.tolist())
morphs=False
try:
    sys.path.insert(0,os.path.dirname(SRC));from deform import add_body_morphs,ARM as ARMN_;free_=np.array([sum(x for g,x in w.items() if g=='head' or g.startswith(('prop_','hair_')) or 'Hand' in g) for w in W]) if STYLE_ else None;add_body_morphs(ob,mask=None if free_ is None else free_<.5);morphs=True
    # a stiff petticoat carries the skirt, so fuller or slimmer figures barely change it below the waist; hands keep their room
    sk=np.array([sum(x for g,x in w.items() if g.startswith('skirt_')) for w in W]);dm=1-globals().get('SKIRT_STIFF',.72)*sk
    for k_ in me.shape_keys.key_blocks[1:]:
        if k_.name.startswith(('build','waist','hips')):c=np.empty(n*3);k_.data.foreach_get('co',c);c=c.reshape(-1,3);k_.data.foreach_set('co',(V+(c-V)*dm[:,None]).ravel())
    # the shaped waist of the bodice is let out again for the young figure: a straight, simple cut
    if STYLE_ and not globals().get('CINCH_YOUNG'):raise StopIteration
    kb=me.shape_keys.key_blocks['age_young'];c=np.empty(n*3);kb.data.foreach_get('co',c);c=c.reshape(-1,3);ph=np.arctan2(V[:,0],-(V[:,1]-CY));r_=np.hypot(V[:,0],V[:,1]-CY);bm=(r_<bodr0(ph,V[:,2])+.008)*(V[:,2]>Z(.945))*(V[:,2]<Z(1.2))*(1-sk)*np.array([1-min(1,sum(x for g,x in w.items() if isarm(g))) for w in W])
    c[:,:2]+=(unit(np.stack([V[:,0],V[:,1]-CY],1))*(cinch(ph,V[:,2])*bm)[:,None]);kb.data.foreach_set('co',c.ravel())
except StopIteration:pass
except Exception as e:
    if STYLE_:raise
    print('no morphs:',e)
if 'metal_old' in bpy.data.materials:pass
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(dict(chains=[dict(name=a_,bones=b_,stiffness=1.5 if a_.startswith('skirt') else 1.2,drag=.5,gravity=0,radius=.02,**(dict(maxAngleDeg=[6,10] if a_.startswith('skirt') else [14,18][:len(b_)])|next((v for k,v in globals().get('SPRINGS',{}).items() if a_.startswith(k)),{}))) for a_,b_ in chains if not a_.startswith('prop_')],colliders=[dict(bone=nm+'UpperLeg',center=[float(x) for x in JT[nm+'UpperLeg']*.5+JT[nm+'LowerLeg']*.5],radius=.065) for nm in('left','right')],note='Blender rest pose, Z up, metres.'),open(H+'/springs.json','w'),indent=1)
cs=COVER.get('capsules',[]) if STYLE_ else [dict(a=(JT[nm+'UpperArm']-unit(JT[nm+'LowerArm']-JT[nm+'UpperArm'])*.05).round(4).tolist(),b=(JT[nm+'UpperArm']+unit(JT[nm+'LowerArm']-JT[nm+'UpperArm'])*(SLV[0]-.012)).round(4).tolist(),radius=round(float(.054*ka),4)) for nm in('left','right')]
json.dump(dict(tris=ST,colours=dict(gown_main='#C4BFFC',gown_trim='#FFFFFF',metal='#F0BB55')|globals().get('COLOURS',{}),coveredSkin=dict(capsules=cs,boxes=COVER.get('boxes',[])+(FEET if globals().get('FEET_COVER',True) and 'FEET' in globals() else []) if STYLE_ else [dict(min=[-.125,-.2,round(WZ+.006,4)],max=[.125,.2,round(float(Z(1.296)),4)]),*FEET]),tightsPatch=[round(x,6) for x in((P.R['tights'][0]+2)/P.TX,1-(P.R['tights'][3]-2)/P.TX,(P.R['tights'][2]-2)/P.TX,1-(P.R['tights'][1]+2)/P.TX)],springs='springs.json',skirtRadius=globals().get('SKR'))|globals().get('EXTRA_JSON',{}),open(H+'/outfit.json.tmp','w'),indent=1,default=float);os.replace(H+'/outfit.json.tmp',H+'/outfit.json')   # never a half-written file
print('TRIS',ST,'verts',n,'morphs',morphs)
