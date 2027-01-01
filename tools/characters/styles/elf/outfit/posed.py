"""The figure in a pose, as the app shows it (root scale 1): used to hang the cape and lay the braid on her as she stands, then take both back to the rest pose."""
import sys,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../body')
def skeleton(arm,name,age=18):
    """rest space -> posed space of every bone, 4x4"""
    from mathutils import Matrix,Quaternion
    import poses
    D=poses.build(arm,poses.POSES[name]) if name else {};rs=poses.rest_scales(age);out={}
    sc=lambda b:rs['shoulder'] if b.endswith('Shoulder') else rs['arm'] if b.endswith('UpperArm') else rs['hand'] if b in('leftHand','rightHand') else rs.get(b,1)
    def go(b):
        if b.name not in out:
            h=b.head_local
            if b.parent:g,S,_,o=go(b.parent);o=o+g@(h-b.parent.head_local)*S
            else:g,S,o=Quaternion(),1.,h.copy()
            g=g@D.get(b.name,Quaternion());S=S*sc(b.name);out[b.name]=(g,S,Matrix.Translation(o)@g.to_matrix().to_4x4()@Matrix.Scale(S,4)@Matrix.Translation(-h),o)
        return out[b.name]
    for b in arm.data.bones:go(b)
    return {k:np.array(v[2]) for k,v in out.items()}
def skin(P,W,M,inverse=False,parent=lambda b:b):
    """linear blend skinning; W: one dict per point. inverse: posed points back to rest. parent: stand-in for bones that are not in M"""
    o=[]
    for p,w in zip(P,W):
        A=sum(M[b if b in M else parent(b)]*x for b,x in w.items())/sum(w.values());o.append((np.linalg.inv(A) if inverse else A)[:3]@np.append(p,1))
    return np.array(o)
