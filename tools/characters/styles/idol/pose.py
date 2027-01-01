"""Poses of the idol (run inside shared/body/poses.py): weight on the left leg, the whole figure swings towards the raised right hand."""
SKIRT_Z = (.60, .65, .70, .75, .80, .85)
SKIRT = ((.275, .285, .290, .290), (.262, .272, .278, .278), (.248, .258, .264, .264), (.232, .244, .250, .248), (.214, .226, .232, .230), (.190, .204, .210, .208))
_wave = dict(wrist=(.335, -.125, 1.335), elbow=(.75, .30, -.85), fingers=(.20, -.06, 1), back=(.10, 1, .10))
KEEP = False
POSES = {
 'idle': dict(rot={'root': [(FY, 2.4)], 'hips': [(FZ, 8), (FY, -7.5)], 'spine': [(FY, 5.5), (FX, -2)], 'chest': [(FY, 4.5), (FX, .5), (FZ, -2)], 'upperChest': [(FZ, -3), (FY, 1.5), (FX, .5)], 'neck': [(FY, -4.5), (FX, 1.5)], 'head': [(FZ, -4), (FY, -8.5), (FX, 1.5)], 'leftShoulder': [(FY, 1.5)], 'rightShoulder': [(FY, 6)]},
   feet=dict(left=(.018, -.004, 8), right=(.034, -.075, 30)), fingers=dict(left='relaxed', right='open_palm'),
   right=_wave, left=dict(wrist=(.345, -.095, .925), elbow=(.55, 1, .25), fingers=(.85, -.25, -.62), back=(.35, -.35, .85))),
 'open': dict(rot={'root': [(FY, -1.8)], 'hips': [(FZ, -6), (FY, 6.0)], 'spine': [(FY, -4.2), (FX, -1.5)], 'chest': [(FY, -3.4), (FZ, 2)], 'upperChest': [(FZ, 3), (FX, -.5)], 'neck': [(FY, 2.5), (FX, 1)], 'head': [(FZ, 3), (FY, 5.5), (FX, 1)], 'leftShoulder': [(FY, -2)], 'rightShoulder': [(FY, 2)]},
   feet=dict(left=(.030, -.065, 32), right=(.014, -.004, 8)), fingers='open_palm',
   left=dict(wrist=(.375, -.150, 1.060), elbow=(.60, .55, -.75), fingers=(.72, -.62, .30), back=(.10, .62, -.78)), right=dict(wrist=(.365, -.165, 1.030), elbow=(.60, .55, -.75), fingers=(.72, -.66, .22), back=(.10, .60, -.80))),
 'chest': dict(rot=stance(head=(-3.2, -1, 1.5)), feet=feet, fingers='relaxed', left=dict(wrist=(.345, -.095, .925), elbow=(.55, 1, .25), fingers=(.85, -.25, -.62), back=(.35, -.35, .85)), right=dict(wrist=(.068, -.175, 1.096), elbow=(1, .25, -.42), fingers=(-.80, .02, .60), back=(.12, -1, .05))),
}
