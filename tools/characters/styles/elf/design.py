"""River guardian: every setting that belongs to the character and not to one part. Plain data, read by stylecfg."""
import numpy as np
FIGURE=dict(heads=.32,height=4,spine=.985,shoulder=.97,arm=.995,neck=1.06)          # taller, smaller head, slender
DEFAULTS=dict(age=24,height=176,build=44,bust=92,waist=65,hips=98,arm=59,face=42,length=80)
COLOURS=dict(hair='#eef0f7',tip='#8fd3d6',iris='#4fcfc0',skin='#fff0e8',gown_main='#5FC3B6',gown_trim='#FFFFFF')
FACE=dict(eye='upturned',eye_mix=.35,brow_tilt=.6,brow='#8f93ad',lash='#26232f')
def ear(s,length=.125,n=24):
    """long ear: rings from the scalp to the hollow, the upper half drawn out to a leaf that points outwards, back and a little up. V, T, F; s = 1 left, -1 right"""
    a=np.arange(n)*2*np.pi/n;h=np.maximum(0,np.sin(a));lo=np.minimum(0,np.sin(a));ax=np.array([60.,46.,25.]);ax/=np.linalg.norm(ax);nr=np.array([.75,-.66,.10]);nr-=ax*(nr@ax);nr/=np.linalg.norm(nr);sd=np.cross(nr,ax);sd=sd if sd[1]>0 else -sd
    wd=.0158*np.cos(a)*np.where(h>0,(1-h*.999)**.34*(1+.62*h),1-.38*abs(lo));C0=np.array([.0850,.0250,1.4340]);V=[];T=[]
    for f,o,g,r in((.72,-.0060,.14,.97),(.94,.0020,.94,.95),(1.,.0072,1.,.93),(.91,.0090,.955,.90),(.64,.0036,.85,.84),(.32,.0026,.52,.74)):      # r: place in the ear's picture, the pink hollow starts at .8
        for i in range(n):
            u=h[i]*g;p=C0+[0,0,lo[i]*.0225*f]+ax*(u*length)+sd*(wd[i]*f)+nr*(o*(1-.35*h[i]) if o>0 else o)+np.array([0,0,.013])*u**2.4-np.array([0,0,.007])*np.sin(np.pi*u)
            V.append((s*p[0],p[1],p[2]));T.append((.5+.5*r*np.cos(a[i]),.5+.5*r*np.sin(a[i])))
    p=C0+nr*.0022+ax*.006;V.append((s*p[0],p[1],p[2]));T.append((.5,.62));F=[];m=5*n
    for k in range(5):F+=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for i in range(n)]
    F+=[(m+i,m+(i+1)%n,len(V)-1) for i in range(n)]
    return np.array(V),np.array(T),[f if s>0 else f[::-1] for f in F]
EARS=ear
TIGHTS=dict(colour='#f7f0e2',alpha=1)                                     # soft ivory stockings
HAIR_PAINT=dict(BASE=(.98,.985,1.),SHADE=(.67,.72,.89),DEEP=(.47,.54,.78),LIGHT=(1.,1.,1.),TIPC=(.80,.95,.97))          # silver: cool lavender blue in the shade, never grey
SHADER=dict(hair=dict(shade='auto',shade2='auto',lean=[.67,.72,.91],lean2=[.58,.64,.88],keep=.5,lustre=.7,crescents=34,feather=.6),skin=dict(shade='#fcdacf',shade2='#f7c8c0'),gown_main=dict(shade='#a3c9dc',shade2='#7da6d2'))
REACH=dict(idle=dict(left=False),open=dict(left=False))               # the free hand touches nothing
POSE='idle'
HEM=.172
APP=dict(lids='upturned',glint='clear',backdrop=dict(colour='#ff9cc4',power=.06),poses=dict(idle=dict(ko='강의 맹세',en='River vow',ja='川の誓い'),open=dict(ko='손 내밀기',en='Offering a hand',ja='手を差し伸べる')))
