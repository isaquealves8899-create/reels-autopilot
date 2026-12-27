import sys;A=sys.argv[:]
import horse as h
from brand import *
shirt()
decal('placa1','placa',.40,(.4965,-.02,.10),(R(90),0,R(90)))
B=bolinha(.15);x0=-2.3
def st(f):
    h.state(f)
    t=(f-100)/30;y=-2.45+1.6*t;B.location=(x0,y,-.78+.15+.42*abs(math.cos(t*4.2))*math.exp(-t*.9));B.rotation_euler=(-y/.15*.6,0,0)
if __name__=='__main__':loop(h.s,st,h.FR,h.OUT)
