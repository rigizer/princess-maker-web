"""Design data of the body. Blender axes: Z up, facing -Y, character-left = +X. Left side only; the right is mirrored.

PROPORTION SHEET
 shared with the head crown 1.620 | chin 1.365 | head pivot and neck loop | hands at 0.90 | about 6.3 heads: 1.620 / (1.620-1.365 = 0.255) = 6.35
 S = 1.620 stature    crotch 0.475 S | hip line 0.52 S | waist 0.615 S | bust line 0.72 S | shoulder joint 0.764 S | knee 0.27 S (legs a little long for the figure)
 widths by eye        shoulders about 1.05 heads over all | waist about 2/3 of the hips | knee 2/3 of the upper thigh | ankle a bit over half of the calf
 arms                 segment fractions 0.186 and 0.146 as in PLOS ONE 0310475 (cites Winter 2009), of the stature a realistic figure would have with this chin height.
                      A realistic head is about 0.13 of the stature, so that stature is 1.365 / 0.87 = 1.569 m: upper arm 0.186 x 1.569 = 0.292, forearm 0.146 x 1.569 = 0.229
 feet                 stand in low-heeled shoes: ground is z 0, heel of the foot 26 mm up, ball 7 mm up
All section tables are in metres."""
import numpy as np
S=1.620;CHIN=1.365;WS=.90
def unit(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
NECK=dict(c=(0,.010,1.345),rx=.032,ry=.035);WRIST=dict(rx=.0235*WS,rz=.0185*WS)
HS=CHIN/.87;UP,FO=.186*HS,.146*HS;A_=UP+FO
Z_CROTCH,Z_HIPS,Z_WAIST,Z_BUST,Z_KNEE=.475*S,.52*S,.615*S,.72*S,.27*S
SH=np.array([.1030,.012,.764*S]);AD=unit([1,0,-1]);EL=SH+AD*UP;WR=EL+unit(AD+[0,-.07,0])*FO
JOINTS=dict(root=(0,0,0),hips=(0,.008,.545*S),spine=(0,.008,.600*S),chest=(0,.006,.655*S),upperChest=(0,.006,.715*S),neck=(0,.016,.793*S),head=(0,.010,1.365),
 leftShoulder=(.020,.004,.783*S),leftUpperArm=SH,leftLowerArm=EL,leftHand=WR,leftUpperLeg=(.0570,.006,.505*S),leftLowerLeg=(.0443,-.005,Z_KNEE),leftFoot=(.0405,.018,.090),leftToes=(.0425,-.088,.026))
PARENT=dict(root=None,hips='root',spine='hips',chest='spine',upperChest='chest',neck='upperChest',head='neck',leftShoulder='upperChest',leftUpperArm='leftShoulder',leftLowerArm='leftUpperArm',leftHand='leftLowerArm',
 leftUpperLeg='hips',leftLowerLeg='leftUpperLeg',leftFoot='leftLowerLeg',leftToes='leftFoot')
TAIL=dict(root=(0,0,.15),head=(0,.010,1.620),leftToes=(.0425,-.150,.022))
# torso: height, half width, front, back
TORSO=np.array([(0.740,0.1085,-0.0660,0.0740),(0.770,0.1100,-0.0690,0.0800),(0.805,0.1115,-0.0730,0.0860),(0.842,0.1110,-0.0745,0.0880),(0.880,0.1060,-0.0740,0.0820),(0.920,0.0980,-0.0700,0.0710),(0.960,0.0895,-0.0650,0.0600),(0.996,0.0860,-0.0625,0.0498),(1.030,0.0850,-0.0630,0.0530),(1.070,0.0885,-0.0710,0.0550),(1.110,0.0940,-0.0830,0.0600),(1.140,0.0980,-0.0920,0.0635),(1.166,0.1005,-0.0940,0.0660),(1.195,0.1010,-0.0820,0.0675),(1.225,0.0995,-0.0630,0.0670),(1.252,0.0920,-0.0480,0.0630),(1.276,0.0740,-0.0370,0.0570),(1.298,0.0500,-0.0290,0.0510),(1.320,0.0330,-0.0230,0.0460)])
# the same outline at the two ends of the age range : 13 = slighter, straight and simple; 30 = a little longer and firmer. The base table is age 18.
YOUNG=np.array([(.740,.1030,-.063,.069),(.770,.1040,-.065,.073),(.805,.1040,-.067,.076),(.842,.1030,-.068,.076),(.880,.0995,-.067,.072),(.920,.0940,-.065,.065),(.960,.0890,-.063,.058),(.996,.0865,-.0615,.054),(1.030,.0865,-.0620,.053),(1.070,.0880,-.0630,.0545),(1.110,.0905,-.0640,.0575),(1.140,.0925,-.0645,.0600),(1.166,.0945,-.0640,.0620),(1.195,.0960,-.0605,.0635),(1.225,.0950,-.0535,.0635),(1.252,.0885,-.0445,.0605),(1.276,.0725,-.0360,.0560),(1.298,.0500,-.029,.051),(1.320,.0330,-.023,.046)])
MATURE=TORSO*np.array([1,1.02,1.0,1.02]);MATURE[-3:]=TORSO[-3:]
T_EXP=2.2
# arm: fraction along it (0 shoulder, 1 elbow, 2 wrist), radius front-back, radius in the arm plane
def arm_s(t):return UP*min(t,1)+FO*max(t-1,0)
ARMR=np.array([(arm_s(t),a,b) for t,a,b in((-.06,.0330,.0320),(.10,.0335,.0325),(.28,.0315,.0308),(.55,.0275,.0275),(.80,.0250,.0252),(1.0,.0240,.0240),(1.20,.0246,.0238),(1.42,.0236,.0222),(1.70,.0214,.0185),(1.88,.0207,.0168),(2.0,WRIST['rx'],WRIST['rz']))])
# leg: height, radius, centre x, centre y
LEG=np.array([(.100,.0200,.0405,.0180),(.122,.0196,.0406,.0176),(.155,.0212,.0410,.0168),(.195,.0264,.0416,.0158),(.240,.0345,.0422,.0146),(.285,.0388,.0427,.0120),(.325,.0390,.0431,.0085),(.370,.0362,.0436,.0025),(.405,.0345,.0440,-.0030),
 (.437,.0352,.0443,-.0055),(.475,.0358,.0450,-.0065),(.540,.0412,.0468,-.0060),(.620,.0482,.0500,-.0030),(.700,.0545,.0540,.0012),(.760,.0575,.0565,.0045),(.830,.0580,.0570,.0070)])
# plain opaque under-slip, waist to upper thigh: height, half width, front, back (a simple tube, no body detail)
UNDER=np.array([(.655,.1120,-.066,.071),(.700,.1140,-.070,.077),(.760,.1165,-.075,.086),(.820,.1175,-.0785,.094),(.870,.1130,-.0790,.090),(.920,.1040,-.0750,.078),(.960,.0960,-.0700,.066),(.992,.0905,-.0670,.060)])
def cubic(x,X,Y):
    X=np.asarray(X,float);Y=np.asarray(Y,float);d=np.diff(Y)/np.diff(X);m=np.empty(len(X));m[0]=d[0];m[-1]=d[-1];m[1:-1]=np.where(d[:-1]*d[1:]>0,2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-30),0)
    x=np.clip(x,X[0],X[-1]);i=np.clip(np.searchsorted(X,x)-1,0,len(X)-2);h=X[i+1]-X[i];t=(x-X[i])/h
    return (2*t**3-3*t**2+1)*Y[i]+(t**3-2*t**2+t)*h*m[i]+(3*t**2-2*t**3)*Y[i+1]+(t**3-t**2)*h*m[i+1]
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k):return -smin(-a,-b,k)
def neckloop(n,z):t=2*np.pi*np.arange(n)/n;return np.column_stack([NECK['rx']*np.sin(t),NECK['c'][1]-NECK['ry']*np.cos(t),np.full(n,z)])
def torso_R(ux,uy,z,T=TORSO):
    a,f,b=(cubic(z,T[:,0],T[:,i]) for i in(1,2,3));cy=(f+b)/2;d=(b-f)/2;n=T_EXP;return ((np.abs(ux)/a)**n+(np.abs(uy)/d)**n)**(-1/n),cy
def cone(P,a,b,ra,rb):a,b=np.array(a),np.array(b);d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);return np.linalg.norm(P-a-t[:,None]*d,axis=1)-(ra+(rb-ra)*t)
def arm_coords(P):
    d2=unit(WR-EL);t1=(P-SH)@AD;t2=(P-EL)@d2;w=ss(-.02,.02,(P-EL)@unit(AD+d2));s=t1*(1-w)+(UP+t2)*w
    q=(P-SH-t1[:,None]*AD)*(1-w)[:,None]+(P-EL-t2[:,None]*d2)*w[:,None];return s,q[:,1],q@np.cross(AD,[0,1,0]),q
def arm_sdf(P):
    s,u,v,q=arm_coords(P);ru,rv=(cubic(s,ARMR[:,0],ARMR[:,i]) for i in(1,2));r=np.hypot(u,v)+1e-9;return np.where(s<0,np.linalg.norm(P-SH,axis=1)-.0325,r-1/np.sqrt((u/r/ru)**2+(v/r/rv)**2))
def upper_sdf(P):
    """torso, neck and arms"""
    P=np.array(P,float);P[:,0]=np.abs(P[:,0]);x,y,z=P.T;zc=np.minimum(z,1.300);cy=torso_R(np.ones_like(x),x*0,zc)[1];r=np.hypot(x,y-cy)+1e-9;R=torso_R(x/r,(y-cy)/r,zc)[0]
    f=smax((r-R)*.93,z-1.300,.03);w=ss(1.335,1.265,z);q=np.hypot(x/(NECK['rx']+.008*w),(y-.010)/(NECK['ry']+.006*w))+1e-9;fn=smax((q-1)*.0335,1.25-z,.02)
    f=smin(f,fn,.026);f=smin(f,cone(P,(.006,.022,1.312),(.074,.016,1.250),.0125,.0220),.045);f=smin(f,arm_sdf(P),.034);u=ss(1.298,1.338,z);f=f*(1-u)+fn*u
    fr=ss(.010,-.012,y);zc=cubic(x,[0,.014,.045,.080,.115],[1.271,1.272,1.271,1.274,1.280]);w=ss(.007,.018,x)*ss(.110,.080,x)*fr
    return f-.0016*np.exp(-((z-zc)/.0085)**2)*w+.0020*np.exp(-(x/.009)**2-((z-1.276)/.010)**2)*fr
def leg_at(z):return [cubic(z,LEG[:,0],LEG[:,i]) for i in(1,2,3)]
def lower_sdf(P):
    """legs and feet; |x| folding keeps the legs apart"""
    P=np.array(P,float);P[:,0]=np.abs(P[:,0]);x,y,z=P.T;el=lambda c,rr:(np.linalg.norm((P-c)/rr,axis=1)-1)*min(rr)
    r,cx,cy=leg_at(z);f=np.hypot(x-cx,y-cy)-r
    f=smax(f,z-.830,.05);f=smax(f,.082-z,.02)
    zk=Z_KNEE+.004;f=f-.0026*np.exp(-((z-zk)/.022)**2-((x-.0443)/.020)**2)*ss(.01,-.02,y)                                  # a hint of the kneecap
    q=P*[.92,1,1];f=smin(f,el((.0405,.030,.060),(.0205,.031,.034)),.024);f=smin(f,cone(q,(.0405*.92,.010,.080),(.0425*.92,-.085,.033),.0178,.0140),.022);f=smin(f,cone(q,(.0405*.92,.026,.047),(.0425*.92,-.086,.0235),.0165,.0140),.020)
    f=smin(f,el((.0428,-.104,.0215),(.0248,.044,.0140)),.020);f=smax(f,.006-z,.006)
    return f
