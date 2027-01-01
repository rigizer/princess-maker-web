# ------------------------------------------------------------------ skirts of the princess (run by build.py). Folds are irregular: fields in pattern.py, shared with the painter
back=lambda p:.5-.5*np.cos(p)
ED=P.edge()
H1=lambda p:Z(.560-.006*back(p));EZ=lambda p:np.interp(wrapabs(p),ED[:,0],ED[:,1])
tier('tier2',lambda p:0*p+Z(.610),lambda p:Z(.486-.010*back(p)),4,5,-.016,.032,.026,quiet=lambda p,z:ss(H1(p)+.012,H1(p)-.030,z))
tier('tier1',lambda p:P.waistz(p)-.004,H1,4,7,-.003,.030,.008,below='tier2',quiet=lambda p,z:1-.75*ss(EZ(p)-.01,EZ(p)+.05,z),hide=lambda p,z:z>float(np.interp(abs(p),ED[:,0],ED[:,1]))+.085)
# overskirt: a fan of columns from the waist to the curved edge, each half with its own folds
BW_=.040;E=P.edge(1400);rE=prof(E[:,0],E[:,1])+.034;ds=np.hypot(np.diff(E[:,0])*(rE[1:]+rE[:-1])/2,np.diff(E[:,1]));S=np.concatenate([[0],np.cumsum(ds)]);cs=S/S[-1]
q0=E[0,0]+BW_*.92/rE[0];topp=E[0,0]+(E[:,0]-E[0,0])*(.72+.28*E[:,0]/PI);topp=np.maximum(topp,q0+np.linspace(0,.02,len(E)));topp=topp+(PI-topp[-1])*cs**8
ep=lambda c:np.interp(c,cs,E[:,0]);ez=lambda c:np.interp(c,cs,E[:,1]);tp=lambda c:np.interp(c,cs,topp)
def obase(p,z):d=np.maximum(P.waistz(p)-z,0);return prof(p,z)+.003+.016*ss(0,.07,d)+.012*ss(.2,.40,d),d
def ofold(c,t,s):
    a,b=P.G['over_l'](c,t)[0],P.G['over_r'](c,t)[0];k=.5*ss(.955,1,c);return (a if s>0 else b)*(1-k)+(b if s>0 else a)*k        # both halves meet at the back
def over(c,t,s,flat=False,o=0.):
    """point of the overskirt: c along the edge 0 front .. 1 back, t waist 0 .. 1 edge"""
    c,t=np.broadcast_arrays(np.asarray(c,float),np.asarray(t,float));p=tp(c)*(1-t)+ep(c)*t;z=(P.waistz(tp(c))+.004)*(1-t)+ez(c)*t;r,d=obase(p,z);rel=.75 if flat else .75+(ofold(c,t,s)-.75)*(1-.72*ss(.45,.95,t)*(1-ss(.34,.62,c)))      # the free front edge stays calm
    return pol(p*s,z-(0 if flat else .012*(rel-.75)*ss(.5,1,t)*ss(.1,.3,d)),np.maximum(r+.044*ss(.02,.30,d)*(rel-.75),crest(TR['tier1'],p*s,z)+.005)+o)
def overn(c,t,s,mix=.6):
    e=.004;f=lambda flat:unit(np.cross(over(np.minimum(c+e,1),t,s,flat)-over(np.maximum(c-e,0),t,s,flat),over(c,np.minimum(t+.03,1),s,flat)-over(c,np.maximum(t-.03,0),s,flat)))*-s
    return unit(f(False)*mix+f(True)*(1-mix))
def osurf(p,z,s=1):r,d=obase(p,z);return pol(p*s,z,r+.038*.35*ss(.03,.34,d))
def bandtop(cc):
    L_=np.hypot((tp(cc)-ep(cc))*np.interp(ep(cc),E[:,0],rE),P.waistz(tp(cc))+.004-ez(cc));e=1e-3;tx=np.stack([(ep(np.minimum(cc+e,1))-ep(np.maximum(cc-e,0)))*np.interp(ep(cc),E[:,0],rE),ez(np.minimum(cc+e,1))-ez(np.maximum(cc-e,0))],-1);tx=unit(tx)
    cl=np.stack([(tp(cc)-ep(cc))*np.interp(ep(cc),E[:,0],rE),P.waistz(tp(cc))+.004-ez(cc)],-1)/np.maximum(L_,1e-6)[:,None];sn=np.abs(cl[:,0]*tx[:,1]-cl[:,1]*tx[:,0]);tb=np.clip(1-BW_/np.maximum(L_*sn,1e-4),0,1);tb[0]=0;return tb
def border(s,cc):
    """moon-phase band laid on the edge: same folds, a touch in front"""
    tb=bandtop(cc)
    nb=overn(cc,0*cc+1,s);ni=overn(cc,tb,s);b0,b1=over(cc,tb,s),over(cc,0*cc+1,s);mid=over(cc,(tb+1)/2,s)+(nb+ni)/2*.0026;Gg=np.stack([b0-ni*.001,b0+ni*.0014,mid,b1+nb*.0016,b1-nb*.0006]);bx=P.R['border'];al=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff((b0+b1)/2,axis=0),axis=1))]);cyc=max(.2,round(al[-1]/(BW_*2048/120)*5)/5);uu=al/al[-1]*cyc;tg=unit(np.gradient((b0+b1)/2,axis=0));shr=((b0-b1)*tg).sum(1)/al[-1]*cyc
    bb=len(V);wf=skirtw();vr=[0.,.02,.5,.98,1.];n_=len(cc)
    for i in range(5):
        for j in range(n_):V.append(Gg[i,j]);N.append(unit(ni[j]*(1-vr[i])+nb[j]*vr[i]));W.append(wf(Gg[i,j]));C.append((1,1,1))
    for i in range(4):
        for j in range(n_-1):
            t=int((uu[j]+uu[j+1])/2);q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];A=[Gg[x,y] for x,y in q]
            if np.cross(A[2]-A[0],A[3]-A[1])@nb[j]<0:q=q[::-1]
            F.append([bb+x*n_+y for x,y in q]);UV.append([((uu[y]-t+shr[y]*(.5-vr[x]))*2048,bx[1]+2+vr[x]*(bx[3]-bx[1]-4)) for x,y in q]);MT.append(TRIM)
    RNG.setdefault('border',[]).append((bb,len(V)));ST['border']=ST.get('border',0)+8*(n_-1)
for s in(1,-1):
    key='over_l' if s>0 else 'over_r';cc=[*P.G[key].cols(4),1.];k=0
    while k<len(cc)-1:                                                     # never leave the curved front with long straight pieces
        if cc[k+1]-cc[k]>(.030 if cc[k]<.45 else .040):cc.insert(k+1,(cc[k]+cc[k+1])/2)
        k+=1
    cc=np.array(cc);tr=np.array([0,.07,.16,.27,.40,.55,.72,.87,1.]);tb=bandtop(cc);tm=np.array([t/tr[-2]*tb if t<1 else 0*cc+1 for t in tr]);cm=np.broadcast_to(cc,tm.shape);x0,y0,x1,y1=P.M[key];add('overskirt',over(cm,tm,s,o=-.0010),np.stack([x0+1+cm*(x1-x0-2),y0+1+tm*(y1-y0-2)],-1),MAIN,overn(cm,tm,s),skirtw(),line=.9);border(s,cc)
