"""Poses of the shrine character: both hands carry the bell in every pose. Runs inside shared/body/poses.py.
The grip (wrist offsets from the bell's centre, hand directions, finger angles) was fitted numerically: no point of a hand lies inside the ball, and
palms, fingertips and thumbs touch it."""
KEEP=False
HANG.update({'sleeve_':.45})                                       # the hanging part of the sleeves stays more or less plumb
BELL_R=.040
GRIP=dict(
 left=dict(offset=(0.0838, -0.0284, -0.0439),fingers=(-0.9812, -0.1581, 0.1105),back=(0.0845, -0.8672, -0.4908),curl=dict(index=(9.6,21.9,12.1,3),middle=(11.3,23.2,12.8,0),ring=(17.0,14.6,8.0,-1),little=(25.2,11.3,6.2,-3),thumb=((1.6,13.8,0.0),(7.2,0.0,0.0),(5.8,0.0,0.0)))),
 right=dict(offset=(0.0902, -0.0206, -0.0577),fingers=(-0.9932, -0.0978, -0.0634),back=(0.1105, -0.6166, -0.7795),curl=dict(index=(15.8,21.6,11.9,3),middle=(13.9,27.4,15.1,0),ring=(11.6,33.0,18.1,-1),little=(24.9,35.9,19.7,-3),thumb=((3.1,18.8,0.0),(8.6,0.0,0.0),(6.9,0.0,0.0)))),
)
BELL=dict(idle=(0,-.238,1.125),default=(0,-.250,1.030),ring=(0,-.255,1.185))                  # centre of the bell, root scale 1
def hold(c):
    o=dict(fingers={k:g['curl'] for k,g in GRIP.items()})
    for k,sg in(('left',1),('right',-1)):g=GRIP[k];w=g['offset'];o[k]=dict(wrist=(w[0]+sg*c[0],c[1]+w[1],c[2]+w[2]),elbow=(.55,.75,-.9),fingers=g['fingers'],back=g['back'])
    return o
calm=lambda head,lean=.5:stance(lean=lean,tilt=.5,turn=-2,head=head,drop=-1.5)
_f=dict(left=(.010,-.006,4),right=(0,-.022,9))
POSES=dict(idle=dict(rot=calm((-3.5,2.5,2.5)),feet=_f,**hold(BELL['idle'])),default=dict(rot=calm((-1.5,1.5,3.5)),feet=_f,**hold(BELL['default'])),ring=dict(rot=calm((-4.5,3,3.5)),feet=_f,**hold(BELL['ring'])))
