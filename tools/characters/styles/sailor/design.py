"""Settings of the harbour navigator."""
DEFAULTS = dict(age=20)
COLOURS = dict(hair='#638fd6', tip='#9adbe6', iris='#5b9df0', skin='#f0c0a3', gown_main='#50609a', gown_trim='#FFFFFF')
SHADER = dict(skin=dict(shade='auto', shade2='auto', flush=.10), hair=dict(lustre=.85, lift=.7, crescents=34, feather=.6), gown_main=dict(deep=.22, shade='#aeb0dc', shade2='#8b8cc2'))
FACE = dict(eye='upturned', eye_mix=.35, brow_tilt=1.5, brow='#6a4a44', blush='#ee5c60', blush_op=1.05, lip='#c8604f')
POSE = 'idle'
APP = dict(poses={'idle': dict(ko='가벼운 경례', en='A light salute', ja='軽い敬礼'), 'chest': dict(ko='가슴에 손', en='Hand on heart', ja='胸に手を'), 'open': dict(ko='나침반 들기', en='Holding a compass', ja='羅針盤を持つ')}, backdrop=dict(colour='#9cc8ff', power=.18))
REACH = {'idle': {'right': False}}
