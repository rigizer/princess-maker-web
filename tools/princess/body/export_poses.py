"""body.blend -> poses_delta.json (glTF axes)"""
from common import *
sys.path.insert(0,ROOT);import poses
bpy.ops.wm.open_mainfile(filepath=ROOT+'/body.blend');poses.export(bpy.data.objects['Armature'])
