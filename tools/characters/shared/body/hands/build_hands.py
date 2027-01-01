"""Hands: mesh, bones, weights, poses, renders.
Run:  python build_hands.py [--only pose,pose]
Reads no input files.
Left hand local space: wrist at origin, fingers +Y, back of hand +Z, palm -Z, thumb +X.
"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
R = math.radians
V = lambda *a: np.array(a, float)
unit = lambda v: v / np.linalg.norm(v)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ------------------------------------------------------------------ design
# name, knuckle centre, splay deg (+ = towards thumb), phalanx lengths, width scale, web distance past knuckle
FINGERS = [
    ("Index",  V(.0228, .0735, .0015), 4.0,  (.0435, .0275, .0215), 1.00, .0165),
    ("Middle", V(.0060, .0760, .0030), 0.6,  (.0470, .0310, .0215), 1.02, .0172),
    ("Ring",   V(-.0104, .0720, .0018), -3.0, (.0435, .0290, .0215), 0.97, .0170),
    ("Little", V(-.0250, .0650, -.0018), -7., (.0345, .0210, .0195), 0.84, .0175),
]
PITCH = (-3, -8, -12)        # resting downward slope of each phalanx
THUMB = dict(cmc=V(.0135, .0170, -.0050), dirs=(V(.66, .71, -.23), V(.47, .86, -.19), V(.36, .92, -.17)),
             lens=(.0400, .0310, .0260), nail=V(.72, -.25, .66), w=1.06)
SEG = ("Proximal", "Intermediate", "Distal")
# finger rings: phalanx, fraction, half width, dorsal depth, palmar depth, weight of the more distal bone
RINGS = [
    (0, .60, .00670, .0064, .0072, 0),
    (0, .86, .00668, .0064, .0066, .12),
    (1, .00, .00690, .0067, .0061, .50),
    (1, .20, .00645, .0061, .0064, .90),
    (1, .82, .00580, .0053, .0057, .12),
    (2, .02, .00570, .0053, .0052, .52),
    (2, .30, .00545, .0048, .0058, 1.),
    (2, .70, .00445, .0038, .0049, 1.),
    (2, .93, .00265, .0023, .0029, 1.),
]
TRINGS = [
    (0, .80, .0083, .0078, .0088, .12),
    (1, .00, .0079, .0076, .0078, .50),
    (1, .25, .0070, .0067, .0074, .92),
    (1, .82, .0065, .0061, .0064, .12),
    (2, .02, .0066, .0060, .0060, .52),
    (2, .30, .0066, .0054, .0066, 1.),
    (2, .70, .0054, .0043, .0060, 1.),
    (2, .93, .0032, .0026, .0036, 1.),
]
OCT = [(math.sin(R(a)), math.cos(R(a))) for a in (45, 0, -45, -90, -135, 180, 135, 90)]  # (side, dorsal) TL T TR R BR B BL L

def frame(d, dorsal):
    d = unit(d); z = unit(dorsal - d * dorsal.dot(d)); return np.cross(d, z), d, z   # x, y, z

def finger_joints(f):
    _, k, sp, L, w, _ = f
    P = [k]; F = []
    for l, p in zip(L, PITCH):
        d = V(math.sin(R(sp)) * math.cos(R(p)), math.cos(R(sp)) * math.cos(R(p)), math.sin(R(p)))
        F.append(frame(d, Z)); P.append(P[-1] + d * l)
    return P, F
def thumb_joints():
    P = [THUMB["cmc"]]; F = []
    for d, l in zip(THUMB["dirs"], THUMB["lens"]):
        F.append(frame(d, THUMB["nail"])); P.append(P[-1] + unit(d) * l)
    return P, F
FJ = [finger_joints(f) for f in FINGERS]; TJ = thumb_joints()

def ring(P, F, s, t, hw, up, dn, w=1.):
    c = P[s] + F[s][1] * np.linalg.norm(P[s+1] - P[s]) * t
    x, y, z = F[s]
    if t < .1 and s > 0:                                  # mitre ring at the joint
        y = unit(F[s][1] + F[s-1][1]); z = unit(z - y * z.dot(y)); x = np.cross(y, z)
    return [c + x * a * hw * w + z * b * (up if b > 0 else dn) * w for a, b in OCT]

# ---- implicit form for the palm: metacarpals, pads, thenar, wrist, webs
def cap(p, a, b, ra, rb):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)
def ell(p, c, r, rot=0):
    q = p - c; ca, sa = math.cos(R(rot)), math.sin(R(rot))
    q = np.stack([q[:, 0]*ca + q[:, 1]*sa, -q[:, 0]*sa + q[:, 1]*ca, q[:, 2]], 1)
    k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / r**2, axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def smin(a, b, k):
    h = np.maximum(k - abs(a - b), 0) / k; return np.minimum(a, b) - h*h*k*.25
def sdf(p):
    d = None
    for i, (P, F) in enumerate(FJ):
        w = FINGERS[i][4]; k = P[0]
        a = V(k[0] * .42 - .0005, .016, .0005)
        m = cap(p, a, k, .0118, .0088 * w)
        m = smin(m, cap(p, k, P[0] + F[0][1]*.026, .0086 * w, .0071 * w), .004)
        d = m if d is None else smin(d, m, .011)
    wr = np.sqrt((p[:, 0] / .0235)**2 + (p[:, 2] / .0185)**2); wr = np.maximum((wr - 1) * .0185, p[:, 1] - .008)
    d = smin(d, wr, .010)
    TP = TJ[0]
    th = smin(cap(p, TP[0], TP[1], .0125, .0084), cap(p, TP[1], TP[1] + unit(THUMB["dirs"][1])*.02, .0083, .0074), .004)
    d = smin(d, th, .011)
    d = smin(d, ell(p, V(.0262, .0480, -.0130), V(.0095, .0120, .0042), -35), .008)   # web between thumb and index
    d = smin(d, ell(p, V(.0345, .0590, -.0075), V(.0055, .0100, .0055), -25), .009)   # soft curve into the index side
    d = smin(d, ell(p, V(.0200, .0360, -.0085), V(.0135, .0250, .0115), -28), .010)   # thenar pad
    d = smin(d, ell(p, V(-.0170, .0320, -.0060), V(.0098, .0260, .0105), 7), .010)    # little-finger side pad
    d = smin(d, ell(p, V(-.0005, .0750, -.0050), V(.0290, .0110, .0068), 9), .008)    # pads under the fingers
    return d
def project(p, n=4):
    for _ in range(n):
        e = 2e-4; g = np.stack([(sdf(p + e*a) - sdf(p - e*a)) / (2*e) for a in (X, Y, Z)], 1)
        g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); p = p - g * sdf(p)[:, None]
    return p

# ------------------------------------------------------------------ mesh
def build():
    vs, faces, wt, fixed, rowy = [], [], [], [], []
    def add(p, w=None, fix=True, y=None):
        vs.append(np.array(p, float)); wt.append(w or {"Hand": 1.}); fixed.append(fix); rowy.append(y); return len(vs) - 1
    # row 0 wrist: index 0 on thumb side (+X), then over the back (+Z)
    rows = [[add((.0235*math.cos(2*math.pi*i/16), 0, .0185*math.sin(2*math.pi*i/16))) for i in range(16)]]
    def guess(u, y, zc=0.):
        t = np.clip(y / .08, 0, 1); hw = .0235 + .0135*t
        return V(.0235*(1-t)*0 + hw*math.cos(u) + .000*t, y + .008*t*math.cos(u), .0185*(1-.45*t)*math.sin(u) + zc)
    rows.append([add(guess(2*math.pi*i/16, .0130), fix=False, y=.0130) for i in range(16)])
    def u20(i):                                           # match finger columns
        return 2*math.pi*i/20
    for y in (.0280, .0425, .0570, .0715):
        rows.append([add(guess(u20(i), y), fix=False, y=y + (.0075*max(0, math.cos(u20(i))) - .0075*max(0, -math.cos(u20(i))))*(y/.0715)**2)
                     for i in range(20)])
    # row 6: web ring, shared between neighbouring fingers
    web = []
    for f, (P, F) in zip(FINGERS, FJ):
        web.append(ring(P, F, 0, f[5] / f[3][0], .0078, .0073, .0078, f[4]))
    T, B, M = [None]*9, [None]*9, [None]*5
    nm = [f[0] + "Proximal" for f in FINGERS]
    for k in range(4):
        T[2*k+1] = add(web[k][1] - Y*.0015, {nm[k]: .72, "Hand": .28}); B[2*k+1] = add(web[k][5] + Y*.0008, {nm[k]: .62, "Hand": .38})
    for k in range(5):
        if k in (0, 4):
            j = 0 if k == 0 else 3; c = (0, 7, 6) if k == 0 else (2, 3, 4)
            w = {nm[j]: .60, "Hand": .40}; q = [web[j][a] - Y*o for a, o in zip(c, (.0030, .0035, .0020))]
        else:
            q = [(web[k-1][a] + web[k][b]) / 2 + V(0, o, dz) for a, b, o, dz in ((2, 0, -.0045, -.0010), (3, 7, .0005, -.0012), (4, 6, -.0005, .0012))]
            w = {nm[k-1]: .33, nm[k]: .33, "Hand": .34}
        T[2*k], M[k], B[2*k] = [add(p, dict(w)) for p in q]
    rows.append([M[0]] + T + [M[4]] + B[::-1])
    # palm faces
    def q(*a): faces.append(a)
    def strip(a, b):
        for i in range(len(a)): q(a[i], a[(i+1) % len(a)], b[(i+1) % len(a)], b[i])
    strip(rows[0], rows[1])
    a, b = rows[1], rows[2]
    split = (4, 11); j = 0                                # 1-to-3 quad splits, back and palm
    for i in range(16):
        n = (i+1) % 16
        if i in split:
            t = [b[(j+m) % 20] for m in range(4)]
            A, C = vs[a[i]], vs[a[n]]
            i1, i2 = [add((A*(1-s)+C*s)*.45 + vs[t[m]]*.55, fix=False, y=.0215) for s, m in ((.35, 1), (.65, 2))]
            q(a[i], a[n], i2, i1); q(a[i], i1, t[1], t[0]); q(i1, i2, t[2], t[1]); q(i2, a[n], t[3], t[2]); j += 3
        else:
            q(a[i], a[n], b[(j+1) % 20], b[j % 20]); j += 1
    for r in range(2, 6):
        for i in range(20):
            if r in (2, 3) and i in (18, 19): continue     # opening for the thumb
            q(rows[r][i], rows[r][(i+1) % 20], rows[r+1][(i+1) % 20], rows[r+1][i])
    dead = rows[3][19]
    hole = [rows[2][0], rows[2][19], rows[2][18], rows[3][18], rows[4][18], rows[4][19], rows[4][0], rows[3][0]]
    # fingers
    def tube(base, P, F, rings, names, w, tag):
        prev = base
        for (s, t, hw, up, dn, dw) in rings:
            pts = ring(P, F, s, t, hw, up, dn, w)
            if tag == "Thumb" and s == 1 and t < .5:      # slant the base loops so the web runs up the inner side of the thumb
                pts = [p + F[1][1]*max(0, -o[0])*(.0095 if t == 0 else .0050) for p, o in zip(pts, OCT)]
            if s == 2 and t > .5:                         # fingertip pad: drop the profile for a soft upturned tip
                pts = [p - F[2][2] * (.0004 if t < .8 else .0009) for p in pts]
            if t < .5: W = {names[s]: dw, names[max(s-1, 0)]: 1-dw} if s and dw < 1 else {names[s]: 1.}
            else: W = {names[s]: 1-dw, names[s+1]: dw} if s < 2 and dw else {names[s]: 1.}
            cur = [add(p, W, fix=not (tag == "Thumb" and s == 0)) for p in pts]      # thumb metacarpal rings relax into the web
            for i in range(8): q(prev[i], cur[i], cur[(i+1) % 8], prev[(i+1) % 8])
            prev = cur
        a = prev; q(a[0], a[7], a[3], a[2]) if False else None
        c = P[3] - F[2][2]*.0011*w                        # all-quad cap around a tip vertex
        ci = add(c, {names[2]: 1.})
        for i in (0, 2, 4, 6): q(ci, a[i], a[(i-1) % 8], a[(i-2) % 8])
    for k, f in enumerate(FINGERS):
        base = [T[2*k], T[2*k+1], T[2*k+2], M[k+1], B[2*k+2], B[2*k+1], B[2*k], M[k]]
        tube(base, *FJ[k], RINGS, [f[0]+s for s in SEG], f[4], f[0])
    # thumb: one free ring, then the tube; choose rotation with least twist
    P, F = TJ; tn = ["ThumbMetacarpal", "ThumbProximal", "ThumbDistal"]
    t0 = ring(P, F, 0, .80, .0083, .0078, .0088, THUMB["w"])
    hp = np.array([vs[i] for i in hole]); 
    best = None
    for rev in (0, 1):
        h = hole[::-1] if rev else hole
        for s in range(8):
            hh = h[s:] + h[:s]; e = sum(np.sum((vs[hh[i]] - t0[i])**2) for i in range(8))
            # consistent winding required
            n = np.cross(np.array(vs[hh[2]]) - vs[hh[0]], np.array(vs[hh[4]]) - vs[hh[0]])
            if n @ F[0][1] * (np.cross(t0[2]-t0[0], t0[4]-t0[0]) @ F[0][1]) < 0: continue
            if best is None or e < best[0]: best = (e, hh)
    hh = best[1]
    mid = [add(vs[hh[i]]*.5 + t0[i]*.5, {tn[0]: .88, "Hand": .12}, fix=False) for i in range(8)]
    for i in range(8): q(hh[i], mid[i], mid[(i+1) % 8], hh[(i+1) % 8])
    tube(mid, P, F, TRINGS, tn, THUMB["w"], "Thumb")
    # ---- relax free palm vertices on the implicit form
    p = np.array(vs); free = np.array([not f for f in fixed]); free[dead] = False
    nb = [set() for _ in vs]
    for f in faces:
        for i in range(4): nb[f[i]].add(f[(i+1) % 4]); nb[f[(i+1) % 4]].add(f[i])
    idx = np.where(free)[0]
    for it in range(160):
        new = p.copy()
        for i in idx:
            m = np.mean([p[j] for j in nb[i]], axis=0)
            if rowy[i] is not None: m[1] = .35*m[1] + .65*rowy[i]
            new[i] = p[i]*.4 + m*.6
        new[idx] = project(new[idx], 2); p = new
    p[idx] = project(p[idx], 6)
    full = p.copy(); web_i = list(range(mid[0], mid[0]+16)) + [rows[4][0], rows[4][19]]     # let the thumb web hang like a membrane
    for it in range(60):
        new = p.copy()
        for i in web_i: new[i] = np.mean([p[j] for j in nb[i]], axis=0)
        p = new
    k = np.array([np.interp(OCT[i % 8][0], (-.7, 0, .7), (.80, .45, .05)) for i in range(16)] + [.8, .8])[:, None]   # inner side thins, outer side keeps its muscle
    p[web_i] = k*p[web_i] + (1-k)*full[web_i]
    # palm weights: thumb metacarpal and knuckle influence, then a light diffusion
    def setw(i, n, w): wt[i] = {n: w, "Hand": 1-w}
    for r, c, w in ((2, 0, .22), (2, 19, .40), (2, 18, .38), (3, 18, .62), (4, 18, .55), (4, 19, .55), (4, 0, .35), (3, 0, .42),
                    (3, 17, .25), (4, 17, .20), (2, 17, .15), (3, 1, .15), (4, 1, .10)): setw(rows[r][c], tn[0], w)
    for k in range(4):
        setw(rows[5][2+2*k], nm[k], .30); setw(rows[5][18-2*k], nm[k], .22)
    pal = [i for r in rows[1:6] for i in r if i != dead] + [i for i in range(mid[0], mid[0]+16)]
    for _ in range(4):
        W2 = {}
        for i in pal:
            acc = {}
            for s, j in [(.6, i)] + [(.4/len(nb[i]), j) for j in nb[i]]:
                for n, w in wt[j].items(): acc[n] = acc.get(n, 0) + s*w
            top = dict(sorted(acc.items(), key=lambda x: -x[1])[:4]); S = sum(top.values()); W2[i] = {n: w/S for n, w in top.items() if w/S > .01}
        for i, w in W2.items(): S = sum(w.values()); wt[i] = {n: x/S for n, x in w.items()}
    # drop the unused vertex
    keep = [i for i in range(len(p)) if i != dead]; rm = {o: n for n, o in enumerate(keep)}
    p = p[keep]; wt = [wt[i] for i in keep]; faces = [tuple(rm[i] for i in f) for f in faces]
    nskin = len(faces)
    # ---- nails: small curved plates, cuticle sunk into the skin, rounded almond tip
    bvh = BVHTree.FromPolygons([Vector(a) for a in p], faces); p = list(p)
    for (P, F), w, name in [(FJ[k], FINGERS[k][4], FINGERS[k][0]+"Distal") for k in range(4)] + [(TJ, THUMB["w"]*1.12, "ThumbDistal")]:
        x, y, z = F[2]; L = np.linalg.norm(P[3]-P[2]); gr, H = [], []
        for r, (t, hw, arc) in enumerate(NAIL):
            row, hs = [], []
            for c, s in enumerate((-1, -.55, 0, .55, 1)):
                q0 = P[2] + y*L*(t + arc*s*s) - x*s*hw*w
                if r < 2:
                    hit = bvh.ray_cast(Vector(q0 + z*.03), Vector(-z))[0]
                    h = (np.array(hit) - q0) @ z + (.00035 if abs(s) == 1 else .00060)
                else:                                     # free edge: carry the nail bed straight on
                    h = H[1][c] + (H[1][c] - H[0][c]) * (t - NAIL[1][0]) / (NAIL[1][0] - NAIL[0][0]) * 1.15
                hs.append(h); row.append(len(p)); p.append(q0 + z*h); wt.append({name: 1.})
            gr.append(row); H.append(hs)
        for a, b in zip(gr, gr[1:]):
            for i in range(4): faces.append((a[i], b[i], b[i+1], a[i+1]))
    return np.array(p), faces, wt, nskin
# nail rows: fraction of last phalanx, half width, how far the sides bend (fraction)
NAIL = [(.30, .00335, .09), (.68, .00400, .0), (.99, .00300, -.10)]

# ------------------------------------------------------------------ Blender scene
def new_mesh(side, data):
    p, faces, wt, nskin = data; s = 1 if side == "left" else -1
    me = bpy.data.meshes.new(side + "_hand")
    fs = [f if s > 0 else f[::-1] for f in faces]
    me.from_pydata([(s*a, b, c) for a, b, c in p], [], fs); me.update()
    # orient outward
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.index < nskin])
    for f in bm.faces: f.smooth = True
    bm.faces.ensure_lookup_table(); bm.to_mesh(me); bm.free()
    col = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    nail = {v for f in faces[nskin:] for v in f}
    for i in range(len(p)): col.data[i].color = (1, .76, .76, 1) if i in nail else (1, 1, 1, 1)
    ob = bpy.data.objects.new(side + "_hand", me); bpy.context.collection.objects.link(ob)
    for i, w in enumerate(wt):
        for n, x in w.items():
            g = ob.vertex_groups.get(side + n) or ob.vertex_groups.new(name=side + n); g.add([i], x, "REPLACE")
    me.materials.append(toon())
    # UV: back / palm islands split along the sides
    uv = me.uv_layers.new(name="UVMap")
    for f in me.polygons:
        up = f.normal.z > 0 or f.index >= nskin
        for li, vi in zip(f.loop_indices, f.vertices):
            x, y, z = p[vi]; uv.data[li].uv = ((.25 if up else .75) + x*2.4*(1 if up else -1) - .02, .04 + y*2.4*2/2*1.0)
    return ob
def new_rig(side):
    s = 1 if side == "left" else -1
    arm = bpy.data.armatures.new(side + "_rig"); ob = bpy.data.objects.new(side + "_rig", arm); bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode="EDIT")
    m = lambda v: Vector((s*v[0], v[1], v[2]))
    def bone(n, a, b, z, par, con):
        e = arm.edit_bones.new(side + n); e.head, e.tail = m(a), m(b); e.align_roll(m(z)); e.parent = par; e.use_connect = con; return e
    h = bone("Hand", V(0, 0, 0), V(0, .07, 0), Z, None, False)
    for f, (P, F) in zip(FINGERS, FJ):
        par = h
        for i, n in enumerate(SEG): par = bone(f[0]+n, P[i], P[i+1], F[i][2], par, i > 0)
    par = h; P, F = TJ
    for i, n in enumerate(("Metacarpal", "Proximal", "Distal")): par = bone("Thumb"+n, P[i], P[i+1], F[i][2], par, i > 0)
    bpy.ops.object.mode_set(mode="OBJECT"); return ob

LIGHT = Vector((-.35, -.35, .87)).normalized()
def toon(name="skin", lit=(1., .80, .70, 1), sh=(.90, .56, .50, 1)):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    g = N("ShaderNodeNewGeometry"); d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.name = "LIGHT"; d.inputs[1].default_value = LIGHT
    L(g.outputs["Normal"], d.inputs[0]); r = N("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = sh; r.color_ramp.elements[1].color = lit
    r.color_ramp.elements[0].position = .46; r.color_ramp.elements[1].position = .50
    mr = N("ShaderNodeMath"); mr.operation = "MULTIPLY_ADD"; mr.inputs[1].default_value = .5; mr.inputs[2].default_value = .5
    L(d.outputs["Value"], mr.inputs[0]); L(mr.outputs[0], r.inputs[0]); e = N("ShaderNodeEmission"); c = N("ShaderNodeVertexColor"); c.layer_name = "Col"; mx = N("ShaderNodeVectorMath"); mx.operation = "MULTIPLY"
    L(r.outputs[0], mx.inputs[0]); L(c.outputs[0], mx.inputs[1]); L(mx.outputs[0] if name == "skin" else r.outputs[0], e.inputs[0]); o = N("ShaderNodeOutputMaterial"); L(e.outputs[0], o.inputs[0])
    return m
def outline_mat():
    if "preview_outline" in bpy.data.materials: return bpy.data.materials["preview_outline"]
    m = bpy.data.materials.new("preview_outline"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    g = N("ShaderNodeNewGeometry"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (.22, .07, .07, 1); t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); o = N("ShaderNodeOutputMaterial")
    L(g.outputs["Backfacing"], x.inputs[0]); L(e.outputs[0], x.inputs[1]); L(t.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); return m

# ------------------------------------------------------------------ poses (degrees: curl toward palm, spread toward thumb side, twist)
def fingers(i, m, r, l, spread=(0, 0, 0, 0)):
    o = {}
    for n, c, s in zip(("Index", "Middle", "Ring", "Little"), (i, m, r, l), spread):
        o[n+"Proximal"] = (c[0], s); o[n+"Intermediate"] = (c[1], 0); o[n+"Distal"] = (c[2], 0)
    return o
def thumb(a, b, c): return {"ThumbMetacarpal": a, "ThumbProximal": b, "ThumbDistal": c}
def place(loc, fwd, back):
    """hand transform: fwd = where the fingers point, back = where the back of the hand faces (character space)"""
    y = Vector(fwd).normalized(); z = Vector(back); z = (z - y*z.dot(y)).normalized(); x = y.cross(z)
    return Matrix.Translation(loc) @ Matrix((x, y, z)).transposed().to_4x4()
def skirt_prop(bpy, toon):
    """simple stand-in cloth, preview only"""
    P = Vector(PINCH); path = [P+Vector((0, .0035, .0065)), P, P+Vector((0, -.003, -.007)), P+Vector((0, .004, -.018)), P+Vector((0, .030, -.030)), P+Vector((0, .075, -.040))]
    hw = [.0100, .0070, .0095, .017, .032, .052]; dp = [.0006, .0002, .0008, .0025, .005, .007]; n = 33; vs, fs = [], []
    for c, w, d in zip(path, hw, dp):
        for i in range(n):
            t = i/(n-1)*2-1; vs.append(c + Vector((t*w, 0, math.cos(t*math.pi*4)*d)))
    for r in range(len(path)-1):
        for i in range(n-1): fs.append((r*n+i, r*n+i+1, r*n+n+i+1, r*n+n+i))
    me = bpy.data.meshes.new("cloth"); me.from_pydata(vs, [], fs)
    for f in me.polygons: f.use_smooth = True
    me.materials.append(toon("cloth", (.62, .70, .92, 1), (.42, .48, .76, 1)))
    o = bpy.data.objects.new("cloth", me); s = o.modifiers.new("s", "SUBSURF"); s.render_levels = 2; bpy.context.collection.objects.link(o); return [o]
PINCH = (.0145, .0764, -.0722)
POSES = {
 "open_palm": {"both": {**fingers((-2, 0, -2), (2, 2, 0), (4, 4, 2), (0, 4, 2), (3, 0, -1, -4)), **thumb((0, 6, 0), (-4, 0, 0), (-8, 0, 0))}},
 "relaxed": {"both": {**fingers((14, 16, 8), (22, 22, 12), (28, 26, 14), (30, 24, 14), (-1, 0, 1, 2)), **thumb((6, -6, 0), (8, 0, 0), (12, 0, 0))}},
 "skirt_hold": {"both": {**fingers((55.9, 35.3, 10.0), (55.2, 42.3, 13.3), (48, 38, 15), (34, 30, 14), (-3.2, -1.5, 0, -3)), **thumb((49.2, 23.1, 39.1), (-4.1, 0, 0), (-11.1, 0, 0))},
                "props": skirt_prop, "center": (.012, .078, -.045), "size": .24},
 "waist_rest": {
   "left":  {**fingers((10, 12, 6), (13, 15, 8), (16, 17, 9), (18, 16, 10), (-2, 0, 1, 4)), **thumb((6, -14, 0), (10, 0, 0), (10, 0, 0))},
   "right": {**fingers((-5, 4, 3), (0, 8, 6), (4, 13, 8), (8, 16, 9), (-2, 0, 1, 4)), **thumb((0, -8, 0), (4, 0, 0), (8, 0, 0))},
   "place": {"left": place((.090, -.170, 1.040), (-.92, -.05, -.38), (0, -1, .10)), "right": place((-.088, -.2035, 1.044), (.92, .05, -.38), (0, -1, .10))},
   "center": (0, -.19, 1.005), "size": .26,
   "views": {"back": ((0, -1, 0), (0, 0, 1)), "palm": ((0, 1, 0), (0, 0, 1)), "side": ((1, -.05, 0), (0, 0, 1)), "three_quarter": ((.6, -.75, .35), (0, 0, 1))}},
}
def basis(side, c, s=0, t=0):
    """bone-local rotation relative to rest. local X = flexion axis, Y = along bone, Z = back of finger"""
    m = 1 if side == "left" else -1
    return (Quaternion((0, 0, 1), R(-s*m)) @ Quaternion((1, 0, 0), R(-c)) @ Quaternion((0, 1, 0), R(t*m)))
def apply(rig, side, pose):
    for pb in rig.pose.bones: pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0)
    for n, a in pose.items(): rig.pose.bones[side+n].rotation_quaternion = basis(side, *a)
def part_of(ob, side):
    """dominant chain per vertex"""
    g = {v.index: v.name[len(side):] for v in ob.vertex_groups}
    return [max(((x.weight, g[x.group]) for x in v.groups))[1] for v in ob.data.vertices]
def check(obs):
    """count intersecting triangle pairs between different fingers, finger vs palm (distal bones only) and between hands"""
    dg = bpy.context.evaluated_depsgraph_get(); parts = {}
    for side, ob in obs.items():
        e = ob.evaluated_get(dg); me = e.data; pt = part_of(ob, side); co = [ob.matrix_world @ v.co for v in me.vertices]
        for f in ob.data.polygons:
            names = [pt[v] for v in f.vertices]; n = names[0]
            chain = "Palm" if any(x == "Hand" or x == "ThumbMetacarpal" for x in names) else n.replace("Proximal", "").replace("Intermediate", "").replace("Distal", "")
            if chain != "Palm" and all(x.endswith("Proximal") for x in names) and "Thumb" not in n: chain += "#prox"
            parts.setdefault((side, chain), []).append([co[v] for v in f.vertices])
    tr = {}
    for k, fs in parts.items():
        vs = [v for f in fs for v in f]; i = 0; pol = []
        for f in fs: pol.append(list(range(i, i+len(f)))); i += len(f)
        tr[k] = BVHTree.FromPolygons(vs, pol)
    out = {}; ks = sorted(tr)
    for i, a in enumerate(ks):
        for b in ks[i+1:]:
            if a[0] == b[0]:
                ca, cb = a[1].replace("#prox", ""), b[1].replace("#prox", "")
                if ca == cb or ("Palm" in (ca, cb) and ("#prox" in a[1]+b[1] or "Thumb" in (ca, cb))): continue
                if "#prox" in a[1] and "#prox" in b[1]: continue    # joined at the web
            n = len(tr[a].overlap(tr[b]))
            if n: out[f"{a[0]}{a[1]} x {b[0]}{b[1]}"] = n
    return out

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    data = build(); sc = bpy.context.scene
    obs, rigs = {}, {}
    for side in ("left", "right"):
        rigs[side] = new_rig(side); ob = obs[side] = new_mesh(side, data); ob.parent = rigs[side]
        md = ob.modifiers.new("Armature", "ARMATURE"); md.object = rigs[side]
    me = obs["left"].data; me.calc_loop_triangles()
    p = data[0]; print("tris per hand", len(me.loop_triangles), "verts", len(p), "length", p[:, 1].max(), "nonquads", sum(len(f.vertices) != 4 for f in me.polygons))
    json_out = {"convention": "Quaternions are [x,y,z,w], bone-local, relative to the rest pose (Blender matrix_basis). In glTF/three.js: node.quaternion = restQuaternion * q. Bone local axes: +Y along the bone, +Z back of finger, curl toward the palm is negative X. 'hands' placement: [location m, quaternion xyzw] of the hand bone in Blender character space (Z up, facing -Y); body arm IK should reach it.", "poses": {}}
    res = {}
    for name, ps in POSES.items():
        o = {"bones": {}, "degrees": {}}
        for side in ("left", "right"):
            for b, a in ps.get(side, ps.get("both", {})).items():
                a = tuple(a) + (0,)*(3-len(a)); ql = basis(side, *a); o["bones"][side+b] = [round(x, 5) for x in (ql.x, ql.y, ql.z, ql.w)]; o["degrees"][side+b] = dict(curl=a[0], spread=a[1], twist=a[2])
        if "place" in ps:
            o["hands"] = {}
            for side, M in ps["place"].items(): q = M.to_quaternion(); o["hands"][side] = [[round(x, 4) for x in M.to_translation()], [round(x, 5) for x in (q.x, q.y, q.z, q.w)]]
        json_out["poses"][name] = o
    json.dump(json_out, open(HERE + "/poses.json", "w"), indent=1)
    rigs["right"].location.x = -.15; rigs["left"].location.x = .15
    bpy.ops.wm.save_as_mainfile(filepath=HERE + "/hands.blend", compress=True)
    only = sys.argv[sys.argv.index("--only")+1].split(",") if "--only" in sys.argv else list(POSES)
    # ---- previews
    for ob in obs.values():
        ob.data.materials.append(outline_mat()); s = ob.modifiers.new("ol", "SOLIDIFY"); s.thickness = .0007; s.offset = 1; s.use_flip_normals = True; s.material_offset = 1; s.use_rim = False
    sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.cycles.transparent_max_bounces = 32; sc.render.resolution_x = sc.render.resolution_y = 640
    sc.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.80, .84, .88, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"
    os.makedirs(HERE + "/renders", exist_ok=True)
    for name in only:
        ps = POSES[name]; duo = "place" in ps
        for side in ("left", "right"):
            apply(rigs[side], side, ps.get(side, ps.get("both", {}))); rigs[side].matrix_world = ps["place"][side] if duo else Matrix()
            obs[side].hide_render = (side == "right" and not duo)
        if duo and "--gap" in sys.argv:
            for g in np.arange(0, .03, .002):
                for sd in ("left", "right"): rigs[sd].matrix_world = ps["place"][sd].copy()
                rigs["right"].matrix_world.translation.y -= g; bpy.context.view_layer.update(); print("POSE gap", round(g, 3), check(obs))
        extra = ps["props"](bpy, toon) if "props" in ps else []
        for ob in obs.values(): ob.modifiers["ol"].show_viewport = False
        bpy.context.view_layer.update(); print("POSE", name, "intersections", check(obs if duo else {"left": obs["left"]}))
        for ob in obs.values(): ob.modifiers["ol"].show_viewport = True
        c0 = Vector(ps.get("center", (.012, .088, -.012))); sz = ps.get("size", .215); tiles = []
        for vn, (d, up) in (ps.get("views", VIEWS) if "--web" not in sys.argv else {"web1": ((.9, .5, .5), (0, 1, 0)), "web2": ((.3, .3, 1), (0, 1, 0)), "web3": ((1, .4, -.3), (0, 1, 0)), "web4": ((.1, .2, -1), (0, 1, 0))}).items():
            if "--web" in sys.argv: c0, sz = Vector((.033, .045, -.012)), .07
            d = Vector(d).normalized(); up = Vector(up); zc = d; xc = up.cross(zc).normalized(); yc = zc.cross(xc)
            cam.matrix_world = Matrix.Translation(c0 + d*.6) @ Matrix((xc, yc, zc)).transposed().to_4x4(); cam.data.ortho_scale = sz; cam.data.clip_start = .01
            l = (d*.75 + yc*.75 - xc*.55).normalized()
            for m in bpy.data.materials:
                if m.use_nodes and "LIGHT" in m.node_tree.nodes: m.node_tree.nodes["LIGHT"].inputs[1].default_value = l
            f = f"{HERE}/renders/{name}_{vn}.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True); tiles.append(f)
        for e in extra: bpy.data.objects.remove(e)
        sheet(tiles, f"{HERE}/renders/sheet_{name}.png")
VIEWS = {"back": ((0, 0, 1), (0, 1, 0)), "palm": ((0, 0, -1), (0, 1, 0)), "side": ((1, 0, .05), (0, 1, 0)), "three_quarter": ((.75, .15, .65), (0, 1, .0))}
def sheet(fs, out):
    from PIL import Image
    im = [Image.open(f).convert("RGB") for f in fs]; w, h = im[0].size; s = Image.new("RGB", (w*len(im)//2, h*2))
    for i, a in enumerate(im): s.paste(a, ((i % 2)*w, (i//2)*h))
    s.save(out)
if __name__ == "__main__": main()
