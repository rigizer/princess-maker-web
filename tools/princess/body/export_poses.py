"""body.blend -> poses_delta.json (glTF axes) and poses_view.json for the viewers"""
from common import *
sys.path.insert(0,ROOT);import poses,json
bpy.ops.wm.open_mainfile(filepath=ROOT+'/body.blend');json.dump(poses.export(bpy.data.objects['Armature']),open(ROOT+'/poses_view.json','w'))
