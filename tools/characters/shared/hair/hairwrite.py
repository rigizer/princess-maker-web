# ---- write hair.blend, hair.glb, springs.json (run by build_hair.py with exec) --------------------------------------------
TEX = HERE + '/tex'; os.makedirs(TEX, exist_ok=True)
if '--notex' not in sys.argv: paint.paint(TEX, Pm)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
ad = bpy.data.armatures.new('hair_rig'); ao = bpy.data.objects.new('hair_rig', ad); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
for b in JN:
    h, pa, tl = JP[b]; e = ad.edit_bones.new(b); e.head = h; e.tail = tl if tl else (h[0], h[1], h[2] + .1)
    if pa: e.parent = ad.edit_bones[pa]; e.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
def srgb(hexc): h = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [c_ / 12.92 if c_ <= .04045 else ((c_ + .055) / 1.055) ** 2.4 for c_ in h]
def material(name, img, props, tint=None, band=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); nt.links.new(t.outputs[0], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = .55; bs.inputs['Metallic'].default_value = 0
    if tint:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        ci = [x for x in mx.inputs if x.type == 'RGBA']; co = [x for x in mx.outputs if x.type == 'RGBA'][0]; nt.links.new(t.outputs[0], ci[0]); ci[1].default_value = (*srgb(tint), 1); nt.links.new(co, bs.inputs['Base Color'])
    if band:                                            # occlusion slot R = highlight band mask
        g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        gn = nt.nodes.new('ShaderNodeGroup'); gn.node_tree = g; bt = nt.nodes.new('ShaderNodeTexImage'); bt.image = bpy.data.images.load(band, check_existing=True); bt.image.colorspace_settings.name = 'Non-Color'
        sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(bt.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[0], gn.inputs[0])
    m.use_backface_culling = True
    for k_, v_ in props.items(): m[k_] = v_
    return m
def mesh(name, S_, mat, morphs):
    P = np.concatenate(S_.P, 1); N = np.concatenate(S_.N); U = np.concatenate(S_.UV); W = np.concatenate(S_.W); Cc = np.concatenate(S_.C); F = np.concatenate(S_.F)
    me = bpy.data.meshes.new(name); me.from_pydata(P[0].tolist(), [], F.tolist()); me.update(); uvl = me.uv_layers.new(name='UVMap'); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); uvl.data.foreach_set('uv', U[li].ravel().astype(np.float32))
    ca = me.color_attributes.new('shade', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', Cc.ravel().astype(np.float32)); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat); me.normals_split_custom_set_from_vertices(nrm(N).tolist())
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.parent = ao; ob.modifiers.new('rig', 'ARMATURE').object = ao
    W = W / W.sum(1, keepdims=True)
    for bi, b in enumerate(JN):
        vg = ob.vertex_groups.new(name=b); idx = np.nonzero(W[:, bi] > .004)[0]
        for i in idx: vg.add([int(i)], float(W[i, bi]), 'REPLACE')
    if name == 'hair':                                  # not exported; for anyone who opens the .blend
        vg = ob.vertex_groups.new(name='fringe_shadow')
        for i in np.nonzero(Cc[:, 3] < .5)[0]: vg.add([int(i)], 1., 'REPLACE')
    if morphs:
        ob.shape_key_add(name='Basis')
        ear = (np.abs(P[0][:, 0]) > .08) & (P[0][:, 2] < Pm['ear']['lobe'][2] + .008) if name == 'hair_metal' else None; keys = [(k_, follow(P[0], k_, ear)) for k_ in ('age_young', 'age_mature', 'jaw_min', 'jaw_max')]
        if name == 'hair': keys = [('hair_short', P[1]), ('hair_long', P[2])] + keys
        for nm, co in keys: ks = ob.shape_key_add(name=nm); ks.data.foreach_set('co', np.asarray(co).ravel().astype(np.float32)); ks.value = 0
    return len(F)
def follow(P, key, ear=None):
    """the head's age and jaw morphs move the fringe hem, the cheek locks and the ear lobes a little; follow them"""
    a = {'age_young': Pm['age']['young'], 'age_mature': Pm['age']['mature'], **Pm['jaw']}[key]; x, y, z = P[:, 0], P[:, 1], P[:, 2]; d = np.zeros_like(P); front = ss(.03, -.03, y)
    d[:, 0] = np.sign(x) * a['cheek_dx'] * np.exp(-((z - a['cheek_z']) / .05) ** 2) * front * ss(.03, .07, np.abs(x))
    d[:, 2] = a['fringe_dz'] * ss(C[2] + .06, FRZ + .01, z) * ss(-.03, -.07, y) * ss(FRZ - .05, FRZ - .02, z)
    if ear is not None:
        m = ear[:, None]; d = d * (1 - m) + m * st(np.sign(x) * a['lobe'][0], a['lobe'][1], a['lobe'][2])
    return P + d
cnt = {}
_mm = os.path.normpath(HERE + '/../outfit/tex/metal.png'); METAL_MAP = _mm if os.path.exists(_mm) else TEX + '/accessory_map.png'      # one picture for all metal: the outfit's own if it has one
if SC.num('COLOURS', 'hair', None): Pm['base_colour_default'] = SC.num('COLOURS', 'hair', None)
def vtags(S_):
    t = np.empty(S_.n, dtype='U12'); F_ = np.concatenate(S_.F)
    for f_, g_ in zip(F_, S_.tag): t[f_] = g_
    return t
os.makedirs(HERE + '/work', exist_ok=True); _P = np.concatenate(hair.P, 1)      # for clearance.py: the hair as built, before export
np.savez_compressed(HERE + '/work/hair_check.npz', P=_P, F=np.concatenate(hair.F), tag=vtags(hair), ftag=np.array(hair.tag), **{k_: follow(_P[0], k_) for k_ in ('age_young', 'age_mature', 'jaw_min', 'jaw_max')})
cnt['hair'] = mesh('hair', hair, material('hair', TEX + '/hair_map.png', {'soft_width': .0006, **Pm.get('look', {})}, Pm['base_colour_default'], TEX + '/hair_band.png'), True)
if bow.P: cnt['bow'] = mesh('hair_bow', bow, material('gown_main', os.path.normpath(HERE + '/' + Pm['bow']['texture']), {}), False)
if metal.P: cnt['tiara_earrings'] = mesh('hair_metal', metal, material('metal', METAL_MAP, {}), True)
tags = {}
for t_ in hair.tag: tags[t_] = tags.get(t_, 0) + 1
print('tris', cnt, sum(cnt.values()), 'bones', len(JN), 'by group', tags)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=HERE + '/hair.blend', compress=True)
bpy.ops.export_scene.gltf(filepath=HERE + '/hair.glb', export_format='GLB', export_yup=True, export_skins=True, export_def_bones=False, export_morph=True, export_morph_normal=False, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_extras=True, export_rest_position_armature=True)
# ---- springs ------------------------------------------------------------------------------------------------------------
yup = lambda p: [round(float(p[0]), 4), round(float(p[2]), 4), round(float(-p[1]), 4)]
ch = []
cfgs = [(f'back{i + 1}', dict(stiffness=.55, drag=.45, gravity=.12, radius=.024)) for i in range(5)] + [(n_, dict(stiffness=.70, drag=.45, gravity=.10, radius=.014)) for n_ in ('sideL', 'sideR')] + \
       [(n_, dict(stiffness=1.6, drag=.55, gravity=.04, radius=.008)) for n_ in ('fringeL', 'fringeC', 'fringeR')] + [(n_, dict(stiffness=.45, drag=.35, gravity=.10, radius=.010)) for n_ in ('ribbonL', 'ribbonR')]
cfgs = globals().get('SPRINGS', cfgs)                    # a style: [(chain name, dict(stiffness=, drag=, gravity=, radius=, ...)), ...]
for nm, cfg in cfgs:
    bs = [b for b in JN if b.startswith('hair_' + nm + '_')]; ch.append(dict(name=nm, parent='head', bones=bs, tail_end=yup(JP[bs[-1]][2]), **(dict(colliders=[] if nm.startswith('fringe') else ['head', 'neck', 'upperChest', 'shoulderL', 'shoulderR']) | cfg)))
json.dump({'axes': 'glTF Y up, metres, rest pose', 'note': 'Weights are in the mesh (JOINTS_0/WEIGHTS_0). stiffness, drag and gravity are starting values; tune in the app. Fringe chains are stiff and short: they only let the hem sway a few millimetres.',
           'triangles': cnt, 'default_hair_colour': Pm['base_colour_default'], 'chains': ch,
           'colliders': [{'name': 'head', 'bone': 'head', 'type': 'sphere', 'centre': yup([0, .006, 1.492]), 'radius': .101}, {'name': 'neck', 'bone': 'neck', 'type': 'capsule', 'from': yup([0, .0135, 1.365]), 'to': yup([0, .0135, 1.30]), 'radius': .052},
                         {'name': 'upperChest', 'bone': 'upperChest', 'type': 'capsule', 'from': yup([-.03, -.006, 1.22]), 'to': yup([.03, -.006, 1.22]), 'radius': .090},
                         {'name': 'shoulderL', 'bone': 'leftUpperArm', 'type': 'capsule', 'from': yup([.115, .012, 1.225]), 'to': yup([.175, .012, 1.165]), 'radius': .052}, {'name': 'shoulderR', 'bone': 'rightUpperArm', 'type': 'capsule', 'from': yup([-.115, .012, 1.225]), 'to': yup([-.175, .012, 1.165]), 'radius': .052}]},
          open(HERE + '/springs.json', 'w'), indent=1)
