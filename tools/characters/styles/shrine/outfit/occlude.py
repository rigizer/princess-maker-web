# Vertex G of the outfit, like the shared one, but measured in the pose in which the clothes are worn: in the rest pose the sleeves would lie inside the hakama. Run by finish.py.
def _as_worn(P_,N_,W_):
    w=[]
    for d in W_:
        o={}
        for b,x in (d or {'hips':1.}).items():b=b if b in WN.ix else 'hips';o[b]=o.get(b,0)+x          # skirt chains hang with the hips
        w.append(o)
    M_=WN.mat(w)
    return np.einsum('nij,nj->ni',M_[:,:3,:3],P_)+M_[:,:3,3],None if N_ is None else unit(np.einsum('nij,nj->ni',M_[:,:3,:3],N_))
_body=[Vector(v) for v in _as_worn(BV,None,BW)[0]]
_s=open(H+'/../base/outfit/occlude.py').read();_a='_V=np.array(V,float);_N=unit(np.array(N,float))';assert _a in _s and '+vec,' in _s
exec(compile(_s.replace(_a,'_V,_N=_as_worn(np.array(V,float),unit(np.array(N,float)),W)').replace('+vec,','+_body,'),'occlude.py','exec'))
