# ------------------------------------------------------------------ vertex G: how hidden each point is, by rays against the finished outfit and the body (run by finish.py)
import time;_t0=time.time();_V=np.array(V,float);_N=unit(np.array(N,float));OB=BVHTree.FromPolygons([Vector(v) for v in _V]+vec,[tuple(map(int,f)) for f in F]+[tuple(len(_V)+i for i in f) for f in BF])
_i=np.arange(56)+.5;_r=np.sqrt(_i/56);_a=PI*(1+5**.5)*_i;HEM=np.stack([_r*np.cos(_a),_r*np.sin(_a),np.sqrt(1-_r*_r)],1)
occ=np.zeros(len(_V));_use=np.zeros(len(_V),bool)
for f_ in F:_use[list(f_)]=True
for i in np.nonzero(_use)[0]:
    n_=_N[i];a_=unit(np.cross(n_,[0,0,1.] if abs(n_[2])<.9 else [1.,0,0]));b_=np.cross(n_,a_);o_=Vector(_V[i]+n_*.0025);s_=0.
    for h in HEM:
        d=h[0]*a_+h[1]*b_+h[2]*n_;q=OB.ray_cast(o_,Vector(d),.085)
        if q[0]:s_+=(1-q[3]/.085)**.6
    occ[i]=s_/len(HEM)
_lk=[set() for _ in _V]
for f_ in F:
    for x,y in zip(f_,[*f_[1:],f_[0]]):_lk[x].add(y);_lk[y].add(x)
for _ in range(2):occ=np.array([.55*occ[i]+.45*np.mean([occ[j] for j in _lk[i]]) if _lk[i] else occ[i] for i in range(len(_V))])
_g=np.clip(1-.95*np.maximum(occ-.10,0),.35,1.)
for k_ in('bodice','shoe','strap','sole'):
    for a_,b_ in RNG.get(k_,[]):_g[a_:b_]=.72+.28*np.clip((_g[a_:b_]-.35)/.65,0,1)          # smooth tight parts: soft step only
C=[(c[0],min(c[1],float(g_)),c[2]) for c,g_ in zip(C,_g)];print('occlusion %.1fs, G min %.2f mean %.2f'%(time.time()-_t0,_g[_use].min(),_g[_use].mean()))
