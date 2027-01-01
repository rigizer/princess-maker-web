# Stance of the river guardian: weight on the left leg, one hand over the heart, the other low and open. Runs inside body/poses.py.
SKIRT_Z=(.60,.65,.70,.75,.80,.85);SKIRT=((.155,.160,.163,.163),(.150,.155,.158,.158),(.145,.150,.153,.153),(.138,.144,.147,.147),(.130,.137,.141,.141),(.120,.128,.132,.132))
_st=stance(lean=.9,tilt=1.1,turn=-4,head=(-3.4,5,1.2));_ft=dict(left=(.010,-.010,6),right=(-.004,-.032,15))
POSES={'idle':dict(rot=_st,feet=_ft,fingers='relaxed',curl=dict(left=.5,right=.6),
  right=dict(wrist=(.097,-.176,1.098),elbow=(.38,.55,-1),fingers=(-.86,-.02,.50),back=(.10,-1,.10)),
  left=dict(wrist=(.226,-.075,.838),elbow=(.35,1,-.1),fingers=(.34,-.40,-.86),back=(.55,.80,-.10))),
 'open':dict(rot=_st,feet=_ft,fingers='relaxed',curl=dict(left=.3,right=.75),
  right=dict(wrist=(.124,-.164,1.100),elbow=(.38,.55,-1),fingers=(-.52,.10,.85),back=(.25,-1,.25)),
  left=dict(wrist=(.262,-.175,.905),elbow=(.35,1,-.1),fingers=(.42,-.80,-.42),back=(.20,.42,-.88)))}
