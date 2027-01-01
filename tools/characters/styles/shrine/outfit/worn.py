"""Linear blend skinning in numpy, forward and back, with the bone scales of the default figure. Sleeves and bell are modelled in the pose in which they are
worn (gravity pulls them down there) and then taken back to the rest pose, so the exported character shows exactly the modelled shape."""
import numpy as np
from mathutils import Quaternion,Vector
class Worn:
    def __init__(s,arm,D,rs):
        """D: bone -> rotation in rest space (body/poses.py build()), rs: poses.rest_scales()"""
        B=arm.data.bones;s.ix={};s.G,s.K,s.P,s.R,s.M={},{},{},{},[]
        for b in B:                                                      # parents come first
            n,p=b.name,b.parent.name if b.parent else None;k=rs['shoulder'] if n.endswith('Shoulder') else rs['arm'] if n.endswith('UpperArm') else rs['hand'] if n in('leftHand','rightHand') else rs.get(n,1)
            s.R[n]=b.head_local.copy();s.put(n,(s.G[p] if p else Quaternion())@D.get(n,Quaternion()),(s.K[p] if p else 1)*k,s.P[p]+s.G[p]@(s.R[n]-s.R[p])*s.K[p] if p else s.R[n].copy())
    def put(s,n,G,K,P):
        s.G[n],s.K[n],s.P[n]=G,K,P;s.ix[n]=len(s.M);R=np.array(G.to_matrix())*K;T=np.eye(4);T[:3,:3]=R;T[:3,3]=np.array(P)-R@np.array(s.R[n]);s.M.append(T)
    def chain(s,name,pts,parent,hang=True):
        """new bones name_1, name_2 .. with joints at the worn positions pts; hang 0..1: how far they keep the rest orientation in every pose. Returns the joints at rest"""
        o=[];p=parent
        for i,q in enumerate(pts):
            r=s.R[p]+(s.G[p].inverted()@(Vector(q)-s.P[p]))/s.K[p];o.append(np.array(r))
            if i<len(pts)-1:n=f'{name}_{i+1}';s.R[n]=r;s.put(n,s.G[p]@Quaternion().slerp(s.G[p].inverted(),hang) if i==0 else s.G[p].copy(),s.K[p],Vector(q));p=n
        return o
    def same(s,name,bone):s.R[name]=s.R[bone];s.put(name,s.G[bone],s.K[bone],s.P[bone])                  # a bone that never moves against `bone`
    def pt(s,b):return np.array(s.P[b])
    def mat(s,W):
        o=np.zeros((len(W),4,4))
        for i,w in enumerate(W):
            t=sum(w.values())
            for b,x in w.items():o[i]+=s.M[s.ix[b]]*(x/t)
        return o
    def fwd(s,P,W):M=s.mat(W);return np.einsum('nij,nj->ni',M[:,:3,:3],P)+M[:,:3,3]
    def inv(s,P,W):M=s.mat(W);return np.linalg.solve(M[:,:3,:3],(np.asarray(P,float)-M[:,:3,3])[:,:,None])[:,:,0]
    def invn(s,N,W):n=np.einsum('nji,nj->ni',s.mat(W)[:,:3,:3],np.asarray(N,float));return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
