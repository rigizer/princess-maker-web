"""Poses of the navigator. Narrow coat, feet apart, compass in her left hand, a light salute with the right."""
SKIRT_Z = (.60, .65, .70, .75, .80, .85, .90)
SKIRT = ((.211, .217, .217, .216), (.193, .197, .197, .196), (.178, .182, .182, .181), (.168, .172, .172, .171), (.159, .162, .162, .161), (.148, .151, .151, .150), (.135, .137, .137, .136))
_feet = dict(left=(.030, -.010, 9), right=(.022, -.040, 20))
_st = stance(lean=1.1, tilt=1.9, turn=-5, head=(-5, 4, .5), drop=-.6)
_comp = dict(wrist=(.104, -.185, 1.010), elbow=(.9, .5, -.6), fingers=(-.80, -.42, .12), back=(.10, .74, -.66))
_sal = dict(wrist=(.220, -.137, 1.471), elbow=(1, .15, -.55), fingers=(-.58, -.10, .80), back=(.30, -.86, .25))
POSES = {
 'idle': dict(rot=_st, feet=_feet, fingers=dict(left='cradle', right='flat'), left=_comp, right=_sal),
 'chest': dict(rot=stance(lean=.9, tilt=1.5, turn=-3, head=(-3.5, -1, 1.5)), feet=_feet, fingers=dict(left='cradle', right='relaxed'), left=dict(_comp, wrist=(.150, -.180, .985)), right=dict(wrist=(.072, -.186, 1.096), elbow=(1, .25, -.42), fingers=(-.80, .02, .60), back=(.12, -1, .05))),
 'open': dict(rot=stance(lean=1.0, tilt=1.6, turn=-4, head=(-4, 9, 4)), feet=_feet, fingers=dict(left='cradle', right='relaxed'), left=dict(_comp, wrist=(.135, -.225, 1.075)), right=dict(**skirt_rest(62, .825, CL + .034, (.35, 1, -.05)))),
}
