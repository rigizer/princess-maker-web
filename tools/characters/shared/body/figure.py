"""Age, height and slider data of princess.json: the one place where they are written. recipe.mjs (figure, sliders) reads them.
   python figure.py   writes princess.json beside recipe.mjs (age recipe, sliders, poses; no parts), for previews without an assembled model"""
import json,os,sys
ROOT=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[ROOT,os.path.dirname(ROOT)];import stylecfg as SC
_f=lambda k,d:SC.num('FIGURE',k,d)                            # a style's own proportions: heads and height are added, the rest multiplies
DEFAULT_CM={g:h+int(_f('height',0)) for g,h in {13:156,14:161,15:165,16:168,17:170}.items()};ADULT=172+int(_f('height',0))      # 18 and older: 172 cm for the princess
def lerp(a,b,t):return a+(b-a)*t
def at(g,young,base,old,p=1):return lerp(base,young,(18-g)/5) if g<18 else lerp(base,old,((g-18)/12)**p)
def figure_data(M):
    """M = measures.json. heads = figure height / head height at the default height. spine < 1 shortens the trunk, so at the same height the legs get longer."""
    J=M['joints']
    return dict(comment='bone scales and age, applied by recipe.mjs; uniform scales only, root stands on the floor',recipe=5,ages=[13,30],defaultAge=18,crown=M['crown'],headJointY=J['head'][2],headHeight=round(M['crown']-J['head'][2],4),figurePerCm=round(M['crown']/172,7),
      spineY=J['spine'][2],neckY=J['neck'][2],headHeightExponent=.5,armGain=.6,handHeadShare=.2,
      table={str(g):dict(heads=round(at(g,5.1,5.6,6.0)+_f('heads',0),3),defaultHeight=DEFAULT_CM.get(g,ADULT),age_young=round(max(0,(18-g)/5),4),age_mature=round(max(0,(g-18)/12),4),arm=round(at(g,.89,.91,.94)*_f('arm',1),4),shoulder=round(at(g,1.08,1.08,1.07)*_f('shoulder',1),4),spine=round(at(g,.965,.945,.89,1.3)*_f('spine',1),4),neck=round(at(g,.90,.95,1.06,1.3)*_f('neck',1),4),shapeSliders=g>=18) for g in range(13,31)})
MORPHMAP={k:dict(min=[a,k+'_min'],rest=r,max=[b,k+'_max']) for k,a,r,b in(('build',0,62,100),('bust',78,95,102),('waist',54,69,82),('hips',80,101,108))}|{'face':dict(min=[0,'jaw_min'],rest=55,max=[100,'jaw_max']),'length':dict(min=[0,'hair_short'],rest=80,max=[100,'hair_long'])}
DEFAULTS=dict(age=18,height=172,build=62,bust=95,waist=69,hips=101,arm=59,face=55,length=80)|SC.get('DEFAULTS',{})
if SC.STYLED:DEFAULTS['height']=DEFAULT_CM.get(DEFAULTS['age'],ADULT)
for _k,_v in SC.get('REST',{}).items():MORPHMAP[_k]['rest']=_v                     # slider value at which the modelled shape is shown unchanged
if __name__=='__main__':
    M=json.load(open(ROOT+'/measures.json'));json.dump(dict(version=5,defaults=DEFAULTS,morphMap=MORPHMAP,figure=figure_data(M)),open(ROOT+'/princess.json','w'),indent=1);print('princess.json')
