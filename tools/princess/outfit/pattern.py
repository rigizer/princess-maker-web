"""Shared pattern numbers: atlas regions (px, x0,y0,x1,y1), wave layouts and skirt curves, used by both painter and mesh."""
import numpy as np
TX=2048;PI=np.pi
R=dict(tier1=(0,0,2048,560),tier2=(0,572,2048,850),yokeA=(0,862,1018,1030),yokeB=(1030,862,2048,1030),puff=(0,1042,800,1642),frill=(812,1042,1500,1190),wrist=(1512,1042,2040,1190),blouse=(812,1202,1500,1642),collar=(1512,1202,2040,1300),neckfrill=(1512,1312,2040,1400),gem=(1512,1412,1692,1592),gold=(1712,1412,1792,1492),ivory=(1812,1412,1892,1492),border=(0,1656,2048,1756),goldband=(0,1768,2048,1800),loop=(0,1814,640,2044),tail=(652,1814,1400,2044),knot=(1412,1814,1640,2044),tights=(1652,1814,1716,1878),hairbow=(1732,1818,1988,2042))
M=dict(over=(0,0,1400,1000),bodice=(0,1012,1400,1500),loop=(1412,0,2040,460),tail=(1412,472,1740,1010),knot=(1752,472,2040,700),ribbon=(1412,1022,2040,1098),shoe=(1412,1110,2040,1600),sole=(1752,712,2040,1000))
WV=dict(tier1=9,tier2=11,yokeA=5,yokeB=5,frill=9,wrist=7,neckfrill=7)          # waves painted per tile
TILES=dict(tier1=2,tier2=2,yokeA=4,yokeB=4,frill=1,wrist=1,neckfrill=2)           # tiles around the garment
def warp(u,n,k=1.):return u+k*(.30*np.sin(2*PI*2*u)-.20*np.sin(2*PI*3*u))/n/2      # uneven gathers, periodic over one tile
def unwarp(v,n,k=1.):
    g=np.linspace(-.3,1.3,3201);return np.interp(v,warp(g,n,k),g)
ZT,ZB=1.022,.53;ZBT,ZBB=1.195,.930                                                 # z range of the overskirt and bodice paintings
def waistz(p):p=np.abs(p);return .999-.040*np.exp(-(p/.36)**2)+.006*np.exp(-((p-PI)/.8)**2)
def bodtop(p):p=np.abs(p);return 1.150+.028*np.exp(-((p-.62)/.38)**2)-.004*np.exp(-(p/.25)**2)+.008*np.exp(-((p-PI)/.9)**2)
EDGE=np.array([(2.5,.965),(9,.908),(18,.828),(29,.748),(42,.682),(57,.634),(75,.604),(95,.588),(122,.574),(150,.560),(180,.552)])
def catmull(P,n):
    P=np.asarray(P,float);m=len(P)-1;o=[]
    for u in np.linspace(0,m,n):
        i=min(int(u),m-1);f=u-i;a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,m)];o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def edge(n=1200):E=catmull(EDGE,n);E[:,0]*=PI/180;return E
FOLDS=np.array([.34,.80,1.22,1.66,2.10,2.56,2.98])                                # valley angles of the overskirt folds (half)
def foldwave(p):                                                                # calmer where the front edge turns the side
    return _fw(p)*(1-.62*np.exp(-((np.abs(p)-1.22)/.42)**2))
def _fw(p):                                                                # -1 valley .. 1 ridge
    p=np.abs(p);k=np.concatenate([[-FOLDS[0]+.05],FOLDS,[2*PI-FOLDS[-1]]]);ph=np.interp(p,k,np.arange(len(k)));return -np.cos(2*PI*ph)
