"""Settings of one style: ../style/design.py and ../style/pose.py, which release.sh puts there. Without them the princess values apply."""
import os,runpy
TOP=os.path.dirname(os.path.abspath(__file__));_d=TOP+'/style/design.py'
S={k:v for k,v in runpy.run_path(_d).items() if k.isupper()} if os.path.exists(_d) else {}
STYLED=bool(S);NAME=os.environ.get('STYLE','princess')
def get(k,default=None):return S.get(k,default)
def num(group,k,default):return S.get(group,{}).get(k,default)
POSE=TOP+'/style/pose.py' if os.path.exists(TOP+'/style/pose.py') else None
