"""Where the cap sits on the hair: one plane through the hair's envelope. Used by the cap (outfit) and by the hair under it."""
import json,os,numpy as np
V_=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/params.json'))['volume'];CC_=np.array([0,V_['cy'],V_['cz']])
AX=np.array([.12,.19,1.]);AX=AX/np.linalg.norm(AX);H0=.077
FX=np.array([0,-1.,0]);FX=FX-AX*(FX@AX);FX/=np.linalg.norm(FX);LX=np.cross(AX,FX);LX=LX if LX[0]>0 else -LX      # forward and her left in the cap's plane
def inside(q):
    """below 1: inside the envelope (q relative to its centre)"""
    x,y,z=np.moveaxis(np.asarray(q,float),-1,0);n=V_['n'];return ((np.abs(x)/V_['rx'])**n+(np.abs(y)/np.where(y<0,V_['ryf'],V_['ryb']))**n+(np.abs(z)/np.where(z>0,V_['rzt'],V_['rzl']))**n)**(1/n)
MID=AX*H0
def rim(a,h=H0):
    """distance from the axis to the hair at angle a (0 front, + her left) in the plane h"""
    a=np.asarray(a,float);d=np.cos(a)[...,None]*FX+np.sin(a)[...,None]*LX;lo,hi=np.zeros(a.shape),np.full(a.shape,.2)
    for _ in range(40):m=(lo+hi)/2;i=inside(AX*h+d*m[...,None])<1;lo=np.where(i,m,lo);hi=np.where(i,hi,m)
    return lo
def height(p):return (np.asarray(p,float)-CC_)@AX
