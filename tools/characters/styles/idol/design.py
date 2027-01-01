"""Idol, "prism encore": settings read by the shared build."""
COLOURS = dict(hair='#ffbdd6', tip='#b39cf0', iris='#9f62e4', skin='#fff0e5', gown_main='#ff7fb2', gown_trim='#FFFFFF')
FIGURE = dict()
DEFAULTS = dict(age=19)
FACE = dict(eye='upturned', eye_mix=.45, eye_size=1.03, brow_tilt=2., brow_z=1.0, mouth_w=1.06, blush='#ff8fb4', blush_op=1.1)
POSE = 'idle'
APP = dict(lids='round', glint='sparkle', poses=dict(idle=dict(ko='손 흔들기', en='Waving', ja='手を振る'), open=dict(ko='두 손 펼치기', en='Open hands', ja='両手を広げる'), chest=dict(ko='가슴에 손', en='Hand on heart', ja='胸に手を')))
NORMAL = dict(smile=.55)
HAIR_PAINT = dict(BASE=[1., .985, .985], SHADE=[.93, .76, .87], DEEP=[.84, .62, .80], LIGHT=[1., 1., 1.], TIPC=[.86, .84, 1.])
REACH = {'idle': {'left': False, 'right': False}, 'open': {'left': False, 'right': False}, 'chest': {'left': False}}      # hands that touch nothing follow the arm
SHADER = dict(hair=dict(lustre=.7), gown_trim=dict(deep=.22, shade='#d8cff3', shade2='#bbb0e8'))                           # the pastel petals keep their tint in the shade
