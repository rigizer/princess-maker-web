# One hand on the waist, the other holds the rose. Runs inside shared/body/poses.py.
SKIRT_Z=(.60,.65,.70,.75,.80,.85);SKIRT=((.285,.285,.285,.285),(.275,.275,.275,.275),(.265,.265,.265,.265),(.25,.25,.25,.25),(.235,.235,.235,.235),(.215,.215,.215,.215))
HIP=dict(wrist=(.196,-.025,1.045),elbow=(1,.55,-.15),fingers=(-.57,-.80,-.24),back=(.72,-.62,.25))
ROSE=dict(wrist=(.178,-.160,1.05),elbow=(.55,.35,-1),fingers=(-.50,-.62,.60),back=(.55,-.80,-.30))
_f=dict(left='on_hip',right='hold_stem')
KEEP=False                                              # the rose is in the hand in every pose
POSES={
 'idle':dict(rot=stance(lean=1.1,tilt=1.6,turn=-5,head=(-4.0,3.0,1.5)),feet=feet,fingers=_f,left=HIP,right=ROSE),
 'chest':dict(rot=stance(head=(-3.2,-1,1.5)),feet=feet,fingers=dict(left='relaxed',right='hold_stem'),left=skirt_rest(70,.815,CL+.036,(.25,1,-.05)),right=ROSE),   # the rose alone, the other arm by the skirt
}
