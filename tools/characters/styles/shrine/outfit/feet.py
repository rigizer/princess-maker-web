# ------------------------------------------------------------------ split-toe socks and sandals (run by build.py). The stocking of the body is the sock; two toe caps make the split.
FV=BVHTree.FromPolygons(vec,[f for f in BF if BV[list(f)][:,2].max()<.15 and BV[list(f)][:,0].min()>.0])
for s,nm in((1,'left'),(-1,'right')):
    wft=lambda v,i=0,j=0,nm=nm:(lambda t:{nm+'Foot':1-t,nm+'Toes':t} if 0<t<1 else {nm+('Toes' if t>=1 else 'Foot'):1.})(float(ss(JT[nm+'Toes'][1]+.02,JT[nm+'Toes'][1]-.02,v[1])));m_=np.array([s,1,1])
    sole=lambda y:np.interp(y,[-.151,-.10,-.06,0,.04,.075],[.0070,.0055,.0070,.0165,.0230,.0245])                         # top of the sandal: low at the ball, higher under the heel
    # toe caps: centre x at the back and at the tip, half width, tip y, height
    for xb,xt,hw,ty,hh in((.0300,.0268,.0098,-.1375,.0125),(.0520,.0500,.0142,-.1335,.0112)):
        u=np.linspace(0,1,8);y=-.070+(ty+.070)*np.sin(u*PI/2);R_=np.sqrt(np.maximum(0,1-np.clip((u-.45)/.55,0,1)**2.6));R_[-1]=.02;t=np.arange(10)/10*2*PI;G=[]
        for k in range(8):zc=.0070+hh*.9+.002*(1-u[k]);G.append(np.stack([xb+(xt-xb)*u[k]+hw*(.97+.05*np.sin(PI*u[k]))*R_[k]*np.cos(t),0*t+y[k],zc+np.where(np.sin(t)>0,hh*(1.55-.55*u[k]),hh*.9)*R_[k]*np.sin(t)],-1))
        G=np.array(G);n=gnorm(G,True);n=n if (n*(G-G.mean(1,keepdims=True))).sum()>0 else -n
        for k in range(5):
            for j in range(10):h_=FV.find_nearest(Vector(G[k,j]));n[k,j]=unit(n[k,j]*u[k]/.6+np.array(h_[1])*(1-u[k]/.6)*np.sign(np.array(h_[1])@(G[k,j]-[.043,y[k],.02])))          # the cap's shading grows out of the sock's
        add('tabi',G*m_,np.stack([reg(P.R['tabi'],np.linspace(0,1,11),q) for q in u*.6]),TRIM,n*m_,wft,True,line=ss(.1,.5,u)[:,None]*np.ones((1,10)))
    # sandal: woven top, pale side with a crimson line, flat on the floor
    t=np.arange(28)/28*2*PI;yy=-.038-.113*np.cos(t);q=(yy+.151)/.226;ox=.0435-.0015*np.cos(t)+(.0345-.0035*ss(.25,.75,q))*np.sign(np.sin(t))*np.abs(np.sin(t))**.62;top=np.stack([ox,yy,sole(yy)],-1);yi=-.038+(yy+.038)*.5;inn=np.stack([.0435+(ox-.0435)*.5,yi,sole(yi)],-1);od=unit((top-[.0435,-.038,0])*[1,1,0]);flr=lambda z:np.stack([ox,yy,z],-1);zu=np.broadcast_to([0,0,1.],(2,28,3)).copy()
    G=np.array([inn,top-od*.0012]);uvw=np.stack([(G[...,0]-.005)/.08*300+1736,(G[...,1]+.155)/.24*180+816],-1);uvw=np.concatenate([uvw,uvw[:,:1]],1);add('zori',G*m_,uvw,TRIM,zu,wft,True,line=.2);add('zori',np.array([np.tile([.0435,-.038,float(sole(-.038))],(28,1)),inn])*m_,np.stack([np.tile(uvw[0,:-1].mean(0),(29,1)),uvw[0]]),TRIM,zu,wft,True,line=.2)
    G=np.array([top-od*.0012,top+od*.0008-[0,0,.0012],flr(top[:,2]*.5)+od*.0012,flr(0*ox+.0004)-od*.0006]);add('zori',G*m_,np.stack([reg(P.R['zori'],np.linspace(0,1,29),v_) for v_ in(0,.06,.5,1)]),TRIM,np.stack([unit(od*.5+[0,0,1]),od,od,od])*m_,wft,True,line=np.array([.4,.6,.6,1])[:,None]*np.ones((1,28)))
    # thong: rises between the toes and runs back to both sides over the sock
    for xs in(.0165,.0715):
        A=np.array([.0400,-.112,.006]);B=np.array([xs,-.030,float(sole(-.030))]);pts=[A+[0,0,.010]]
        for q_ in np.linspace(0,1,8):
            g_=A+(B-A)*np.array([q_**1.1,q_,0]);d_=unit([g_[0]-.043,0,.030*(1-abs(g_[0]-.043)/.034)+.002]);h_=FV.ray_cast(Vector((.043,g_[1],.022)),Vector(d_),.08);pts.append((np.array(h_[0]) if h_[0] else g_)+d_*.0045)
        pts.append(B+[0,.004,0]);rope('thong',spl(pts,12)*m_,.0036,P.R['thong'],TRIM,wft,False,6,line=.6)
