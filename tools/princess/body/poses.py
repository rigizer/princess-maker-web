"""Poses as rest-space rotation deltas per bone: world_rot(b) = world_rot(parent, posed) * D_b * rest_rot(b).
Two-bone arm IK reaches a wrist target; fingers (and the joined-hands placement) come from ../hands/poses.json.
export(arm) writes poses_delta.json (glTF axes); apply(arm, name) poses the Blender armature."""
import math,json,os
from mathutils import Vector,Quaternion,Matrix
H=os.path.dirname(os.path.abspath(__file__));HP=os.path.dirname(H)+'/hands/poses.json'
V=lambda *a:Vector(a)
def frame_quat(fingers,back):
    """hand bone orientation: +Y = where the fingers point, +Z = where the back of the hand faces"""
    y=Vector(fingers).normalized();z=Vector(back);z=(z-y*z.dot(y)).normalized();return Matrix((y.cross(z),y,z)).transposed().to_quaternion()
def build(arm,spec):
    B=arm.data.bones;R={b.name:b.head_local.copy() for b in B};RQ={b.name:b.matrix_local.to_quaternion() for b in B};D={b.name:Quaternion() for b in B};par={b.name:b.parent.name if b.parent else None for b in B}
    for b,vs in spec.get('rot',{}).items():
        if b not in D:continue                                # hair bones exist only in the assembled armature
        for ax,deg in vs:D[b]=D[b]@Quaternion(V(*ax),math.radians(deg))
    def G(b):
        q=Quaternion()
        while b:q=D[b]@q;b=par[b]
        return q
    def pos(b):
        p=par[b];return R[b].copy() if p is None else pos(p)+G(p)@(R[b]-R[p])
    hp=json.load(open(HP))['poses'] if os.path.exists(HP) else {};fp=hp.get(spec['fingers'],{})
    for s,sg in(('left',1),('right',-1)):
        a=spec[s];U,Lw,Hn=s+'UpperArm',s+'LowerArm',s+'Hand'
        if 'hands' in fp:
            C=V(0,-.17,1.04);T=(Vector(fp['hands'][s][0])-C)*.90+V(*spec.get('shift',(0,0,0)));x,y,z,w=fp['hands'][s][1];hq=Quaternion((w,x,y,z))
        else:T=V(a['wrist'][0]*sg,*a['wrist'][1:]);hq=frame_quat((a['fingers'][0]*sg,*a['fingers'][1:]),(a['back'][0]*sg,*a['back'][1:]))
        S0=pos(U);hint=V(a['elbow'][0]*sg,*a['elbow'][1:]);l1=(R[Lw]-R[U]).length;l2=(R[Hn]-R[Lw]).length;d=T-S0
        if d.length>(l1+l2)*.998:print('reach',s,round(d.length,3),'>',round(l1+l2,3))
        Ln=min(d.length,(l1+l2)*.998);d.normalize();x=(l1*l1-l2*l2+Ln*Ln)/(2*Ln);h=math.sqrt(max(0,l1*l1-x*x));e=(hint-d*hint.dot(d)).normalized();E=S0+d*x+e*h;T=S0+d*Ln
        g=(R[Lw]-R[U]).rotation_difference(E-S0)
        # let the upper arm roll so that the elbow's hinge follows the bend
        D[U]=G(par[U]).inverted()@g;g=(G(U)@(R[Hn]-R[Lw])).rotation_difference(T-E)@G(U)
        gh=hq@RQ[Hn].inverted();ax=(T-E).normalized();rel=gh@g.inverted();tw=2*math.atan2(Vector((rel.x,rel.y,rel.z)).dot(ax),rel.w);tw=(tw+math.pi)%(2*math.pi)-math.pi
        g=Quaternion(ax,tw*.55)@g;D[Lw]=G(U).inverted()@g;D[Hn]=G(Lw).inverted()@gh
    for s,sg in(('left',1),('right',-1)):                     # planted feet: two-bone leg IK to the rest foot plus a small offset and turn-out
        U,Lw,Ft=s+'UpperLeg',s+'LowerLeg',s+'Foot';ox,oy,yaw=spec.get('feet',{}).get(s,(0,0,0));S0=pos(U);T=R[Ft]+V(ox*sg,oy,0);l1=(R[Lw]-R[U]).length;l2=(R[Ft]-R[Lw]).length;d=T-S0;Ln=min(d.length,(l1+l2)*.99995);d.normalize()
        fq=Quaternion(V(0,0,1),math.radians(yaw*sg));x=(l1*l1-l2*l2+Ln*Ln)/(2*Ln);h=math.sqrt(max(0,l1*l1-x*x));hint=Quaternion(V(0,0,1),math.radians(yaw*sg*.6))@V(0,-1,0);e=(hint-d*hint.dot(d)).normalized();E=S0+d*x+e*h
        tq=Quaternion(V(0,0,1),math.radians(yaw*sg*.35));g=(tq@(R[Lw]-R[U])).rotation_difference(E-S0)@tq;D[U]=G(par[U]).inverted()@g;tq=Quaternion(V(0,0,1),math.radians(yaw*sg*.7));g=(tq@(R[Ft]-R[Lw])).rotation_difference(S0+d*Ln-E)@tq;D[Lw]=G(U).inverted()@g;D[Ft]=G(Lw).inverted()@fq
    for b,(x,y,z,w) in fp.get('bones',{}).items():
        if b in D and not b.endswith('Hand'):D[b]=RQ[b]@Quaternion((w,x,y,z))@RQ[b].inverted()
    return D
FX,FY,FZ=(1,0,0),(0,1,0),(0,0,1)
# gentle stance: weight on the left leg, head tipped a touch, one foot slightly forward and turned out
trunk={'hips':[(FZ,-3),(FY,-1)],'spine':[(FY,1.4),(FX,-1)],'chest':[(FY,1),(FX,1)],'upperChest':[(FZ,1.5),(FX,1)],'neck':[(FY,-1.5),(FX,1.5)],'head':[(FZ,1.5),(FY,-3),(FX,1.5)]}
feet=dict(left=(0,.003,4),right=(.002,-.014,8))
# skirt outer radius from the axis (0, .008), as given by the outfit: height -> radius at 40 / 60 / 80 / 95 degrees from the front
SKIRT_Z=(.60,.65,.70,.75,.80,.85);SKIRT=((.313,.329,.335,.335),(.298,.314,.320,.320),(.280,.295,.300,.300),(.260,.272,.277,.277),(.239,.248,.252,.252),(.214,.220,.223,.223));SKIRT_A=(40,60,80,95)
def skirt_r(z,a):
    import numpy as np;return float(np.interp(z,SKIRT_Z+(.95,),[np.interp(a,SKIRT_A,r) for r in SKIRT]+[np.interp(a,SKIRT_A,SKIRT[-1])-.05]))
CL=.070                                                   # wrist centre to skirt: half a hand plus curled fingers plus clearance
def skirt_rest(a,z,gap,elbow=(.12,1,0)):
    """wrist at angle a (from the front) and height z, hand lying along the slope of the skirt, palm towards it"""
    t=math.radians(a);o=(math.sin(t),-math.cos(t));r=skirt_r(z,a)+gap;s=(skirt_r(z-.14,a)-skirt_r(z,a))/.14
    return dict(wrist=(o[0]*r,.008+o[1]*r,z),elbow=elbow,fingers=(o[0]*s,o[1]*s-.10,-1),back=(o[0],o[1],s))
# the hair hangs straight although the head is tipped
def hang(a):return {b:[(FY,a)] for b in('hair_back1_1','hair_back2_1','hair_back3_1','hair_back4_1','hair_back5_1','hair_sideL_1','hair_sideR_1','hair_ribbonL_1','hair_ribbonR_1')}
POSES={
 'default':dict(rot=trunk|{'leftShoulder':[(FY,4)],'rightShoulder':[(FY,-4)]},feet=feet,fingers='relaxed',                 # arms fall beside the skirt
   **{s:dict(**skirt_rest(78,.790,CL+.015)) for s in('left','right')}),
 'idle':dict(rot=trunk|{'hips':[(FZ,-3),(FY,-1.8)],'spine':[(FY,2.4),(FX,-1)],'chest':[(FY,1.5),(FX,1)],'neck':[(FY,-2),(FX,2)],'head':[(FZ,2),(FY,-4.5),(FX,2)],'leftShoulder':[(FY,3)],'rightShoulder':[(FY,-3)]},feet=feet,fingers='relaxed',                    # hands lightly forward over the skirt
   **{s:dict(**skirt_rest(46,.868,CL+.019,(.52,1,-.1))) for s in('left','right')}),
 'joined':dict(rot=trunk|hang(5)|{'hips':[(FZ,-3),(FY,-3)],'spine':[(FY,3.6),(FX,-1)],'chest':[(FY,1.6),(FX,1)],'neck':[(FY,-2.5),(FX,1.5)],'head':[(FZ,3),(FY,-5),(FX,2)],'leftShoulder':[(FY,3)],'rightShoulder':[(FY,-3)]},feet=dict(left=(0,.003,4),right=(.012,-.034,18)),fingers='waist_rest',shift=(0,-.235,.945),   # one hand resting on the other
   **{s:dict(elbow=(.8,.95,-.45)) for s in('left','right')})}
def apply(arm,name):
    D=build(arm,POSES[name]) if name else {};arm.data.pose_position='POSE'
    for pb in arm.pose.bones:
        r=pb.bone.matrix_local.to_quaternion();pb.rotation_mode='QUATERNION';pb.rotation_quaternion=r.inverted()@D.get(pb.name,Quaternion())@r
def export(arm):
    out={n:{b:[round(x,6) for x in(q.x,q.z,-q.y,q.w)] for b,q in build(arm,sp).items() if q.angle>1e-4} for n,sp in POSES.items()}
    json.dump(out,open(H+'/poses_delta.json','w'));return out
