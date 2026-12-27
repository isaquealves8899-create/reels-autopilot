from lib import *
W,Hh,NS=[int(x) for x in sys.argv[1:4]];OUT=sys.argv[4];FR=[int(x) for x in sys.argv[5:]]
s,cr,man,cm,P=build(W,Hh,NS);suit()
for o in bpy.data.objects:
    if 'short02' in o.name:o.hide_render=True
body(man,y=.17,z=-.30,lean=55);T=arms(man);initcurl(man);C=Croc(cr,P);C.neck(26)
sp0={b.name:b.matrix_basis.copy() for b in man.pose.bones}
# ---------- cenario
def plane(n,size,loc,mat):
    bpy.ops.mesh.primitive_plane_add(size=size,location=loc);o=bpy.context.object;o.name=n;o.data.materials.append(mat);return o
sand=flat('sand',(.85,.52,.20),.95);n=sand.node_tree;no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=9;no.inputs['Detail'].default_value=6;bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;n.links.new(no.outputs[0],bp.inputs['Height']);n.links.new(bp.outputs[0],n.nodes['Principled BSDF'].inputs['Normal'])
g=plane('sand',9,(0,-1.2,0),sand)
wm=flat('water',(.0,.42,.75),.08);n=wm.node_tree;no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.3;no.inputs['Detail'].default_value=4;bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.5;n.links.new(no.outputs[0],bp.inputs['Height']);n.links.new(bp.outputs[0],n.nodes['Principled BSDF'].inputs['Normal'])
plane('water',400,(0,0,-.05),wm)
mt=flat('mont',(.10,.32,.72),1);random.seed(5)
for i in range(16):
    bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=14+random.random()*14,depth=7+random.random()*11,location=(-130+i*16+random.random()*8,95+random.random()*20,2));bpy.context.object.data.materials.append(mt);bpy.context.object.rotation_euler[2]=random.random()*3
for l in [o for o in bpy.data.objects if o.type=='LIGHT']:l.rotation_euler=(.65,.35,.35);l.data.energy=3.0
# ---------- elastico
band=flat('band',(1,.0,.32),.35,.25);cu=bpy.data.curves.new('band','CURVE');cu.dimensions='3D';cu.bevel_depth=.0125;cu.bevel_resolution=3;sp=cu.splines.new('NURBS');N=24;sp.points.add(N-1);sp.use_cyclic_u=True
bo=bpy.data.objects.new('band',cu);s.collection.objects.link(bo);cu.materials.append(band)
from mathutils.bvhtree import BVHTree
def snug(c,tilt):
    dg=bpy.context.evaluated_depsgraph_get();e=cm.evaluated_get(dg);m=e.to_mesh();mw=e.matrix_world;bv=BVHTree.FromPolygons([mw@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons]);e.to_mesh_clear();M=Euler((R(tilt),0,0)).to_matrix();out=[]
    for i in range(N):
        a=2*math.pi*i/N;d=M@V((math.cos(a),0,math.sin(a)));h=bv.ray_cast(c+d*.4,-d,.4);out.append(((h[0]-c).length if h[0] else .1)+.010)
    for _ in range(2):out=[max(out[i],.5*(out[i-1]+out[(i+1)%N])) for i in range(N)]
    return out
def setband(c,rx,rz,tilt,sn=0,wob=0):
    for i in range(N):
        a=2*math.pi*i/N;k=1.0;x=rx*math.copysign(abs(math.cos(a))**.8,math.cos(a));z=rz*math.copysign(abs(math.sin(a))**.8,math.sin(a));sp.points[i].co=(x,0,z,1)
    if sn>0:
        L=snug(c,tilt)
        for i in range(N):
            a=2*math.pi*i/N;q=V(sp.points[i].co[:3]);w=V((L[i]*math.cos(a),0,L[i]*math.sin(a)))*(1+wob*.5);sp.points[i].co=(*q.lerp(w,sn),1)
    bo.location=c;bo.rotation_euler=(R(tilt),0,0)
# ---------- raio x pintado na pele
XE=empty('XR',(.17,-.09,.60));PP=Paint(cm.data.materials[0],XE)
PP.blob('red',-.165,-.07,.165,.10,-14,'muscle',soft=.12);PP.blob('cy',.032,-.015,.026,.095,6,'glow',col=(.15,.95,1),soft=.3);PP.done()
# melancia
mw=flat('melan',(.05,.35,.04),.3);n=mw.node_tree;wv=n.nodes.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=1.6;wv.inputs['Distortion'].default_value=5;wv.inputs['Detail'].default_value=2;tc=n.nodes.new('ShaderNodeTexCoord');n.links.new(tc.outputs['Object'],wv.inputs['Vector']);cr_=n.nodes.new('ShaderNodeValToRGB');cr_.color_ramp.elements[0].color=(.01,.12,.01,1);cr_.color_ramp.elements[1].color=(.25,.72,.10,1);cr_.color_ramp.elements[0].position=.35;cr_.color_ramp.elements[1].position=.6;n.links.new(wv.outputs[0],cr_.inputs[0]);n.links.new(cr_.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color'])
MEL=ball('melao',.125,(0,0,0),mw,32);rd=flat('polpa',(1,.03,.05),.25);MEL.scale=(1.15,1,1);random.seed(3);CH=[]
for i in range(42):
    a=random.random()*6.283;e=random.random()*2-1;d=V((math.cos(a)*math.sqrt(1-e*e),math.sin(a)*math.sqrt(1-e*e),e));bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.014+.026*random.random());o=bpy.context.object;o.scale=(1,1.3,.7);o.data.materials.append(rd if i%4 else mw);CH.append((o,d,.7+1.3*random.random(),random.random()*9))
C2=Cam(s,[
 [(0,(1.15,-1.72,.96),(-.02,-.30,.74),44),(14,(1.12,-1.65,.95),(-.05,-.34,.74),46),(30,(1.02,-1.55,.93),(-.06,-.42,.76),50),(56,(1.0,-1.48,.90),(-.08,-.46,.77),54),(76,(1.35,-1.85,.95),(-.02,-.22,.78),44),(102,(1.62,-1.25,.72),(.06,-.24,.60),52),(165,(1.62,-.98,.68),(.10,-.17,.56),60)],
 [(166,(1.75,-1.95,.92),(-.02,-.42,.70),42),(200,(1.55,-1.60,.82),(-.02,-.40,.66),45),(280,(1.50,-1.20,.74),(.02,-.30,.62),46)],
 [(281,(1.55,-1.10,.72),(.04,-.26,.62),48),(400,(1.45,-.85,.68),(.08,-.20,.60),54)],
 [(401,(1.45,-2.0,1.0),(-.02,-.22,.78),42),(500,(1.2,-1.75,.95),(-.05,-.36,.77),46),(540,(1.45,-2.15,1.0),(-.02,-.30,.76),42),(630,(1.75,-2.6,1.05),(0,-.18,.72),42)]],fst=1.3)
fast(s)
AX2=V((0,-math.cos(R(24)),math.sin(R(24))))
def bandc(f):
    a=V((-.02,-.70,.93)).lerp(V((-.125,-.735,.885)),ss(28,38,f));return a.lerp(V((-.125,-.455,.728)),ss(36,53,f))
def stA(f):
    # mandibula
    snap=3.5*math.sin(f*.9)*(1-ss(8,14,f));cl=25*ss(12,21,f);op=0
    if f>62:op=(2.6*abs(math.sin((f-62)*.42))+.8*math.sin(f*2.3))*ss(62,70,f)*(1-.55*ss(100,120,f))
    a=cl+snap-op;C.jaw(a);C.neck(26+1.6*math.sin(f*.55)*(1-ss(14,24,f))+1.3*math.sin(f*1.1)*ss(62,68,f)*(1-ss(92,104,f)))
    # mao direita (por cima)
    k=ss(9,21,f);ro=ss(60,72,f)
    pR=mix(mix((-.34,-.34,1.03),(-.285,-.345,.845),k),(-.52,-.22,1.18),ro);fR=mix(mix((.85,-.5,-.15),(.97,-.12,-.22),k),(-.25,-.25,1),ro);nR=mix(mix((0,-.3,-1),(-.1,0,-1),k),(0,-1,.0),ro)
    hand(T,'R',pR,fR,nR);curl(man,'R',(20+30*k)*(1-ro)+8*ro,10)
    # mao esquerda: ajuda a fechar, busca o elastico, solta
    l1=ss(9,21,f);l2=ss(21,29,f);l3=ss(36,54,f);l4=ss(58,71,f)
    p=mix((.30,-.32,.36),(.10,-.37,.555),l1);BC=bandc(f);p=mix(p,BC+V((.215,.055,-.02)),l2);p=mix(p,(.50,-.24,1.16),l4)
    fd=mix((-.75,-.6,.1),(-.95,-.2,.22),l1);fd=mix(fd,(-.92,-.30,.1),l2);fd=mix(fd,(.25,-.25,1),l4)
    nn=mix((-.2,0,1),(-.25,0,1),l1);nn=mix(nn,(-.25,-.1,-1),l2);nn=mix(nn,(0,-1,0),l4)
    hand(T,'L',p,fd,nn);curl(man,'L',18+22*l1+20*l2*(1-l4)-42*l4*.9,12+18*l2*(1-l4))
    # elastico
    vis=f>=28;bo.hide_render=not vis
    c=bandc(f);u=ss(35,53,f)
    sn=ss(54,57,f);wob=math.exp(-max(0,f-57)*.35)*math.sin((f-57)*2.2)*.12 if f>57 else 0
    rx=.150*(1-sn)+.117*sn*(1+wob);rz=.165*(1-sn)+(.112+.0035*op)*sn*(1-wob)
    setband(c,.165,.175,-24*(.4+.6*u),sn,wob)
    # tronco reage
    for b in('spine03','spine01','head'):man.pose.bones[b].matrix_basis=sp0[b]
    if ro>0:wrot(man,'spine03','X',-9*ro);wrot(man,'head','X',-6*ro)
    PP.set('red',ss(92,106,f),.22);PP.set('cy',ss(92,106,f),.5+1.6*max(0,math.sin((f-62)*.42))**2)

UP=dict(R=(V((-.52,-.22,1.18)),V((-.25,-.25,1)),V((0,-1,0))),L=(V((.50,-.24,1.16)),V((.25,-.25,1)),V((0,-1,0))))
def trunk(d):
    for b in('spine03','spine01','head'):man.pose.bones[b].matrix_basis=sp0[b]
    wrot(man,'spine03','X',-9*d);wrot(man,'head','X',-6*d)
def snugband(op=0):bo.hide_render=False;setband(V((-.125,-.455,.728)),.117,.112,-24,1,0)
def state(f):
    MEL.hide_render=True
    for c in CH:c[0].hide_render=True
    sk=.02*imp(56,f)*(f<165)+.012*imp(20,f)*(f<56)
    if f<=165:stA(f)
    elif f<=280:
        bo.hide_render=True;g=f-166
        for sd in'LR':
            p,ff,nn=UP[sd];hand(T,sd,p+V((0,0,.03*math.sin(f*.5+(sd=='L')))),ff,nn);curl(man,sd,8,10)
        trunk(1+ .8*bump(200,206,240,270,f))
        a=2*math.sin(f*.4)*(1-ss(192,197,f))+13.5*ss(196,200,f)+11.5*ss(214,217,f)-5*max(0,math.sin((f-222)*.38))*ss(222,226,f)*(1-ss(262,270,f));C.jaw(a);C.neck(26+3*bump(196,200,203,212,f)+2.5*math.sin(f*1.2)*bump(200,204,212,214,f)+4*imp(217,f)*math.sin(f))
        c1=V((-.125,-.47,.60));u=(f-178)/20
        if f<217:
            MEL.hide_render=f<176;u=min(1,u);q=V((-.35,-2.3,.75)).lerp(c1,u);q.z+=.55*4*u*(1-u)*.8;MEL.location=q;MEL.rotation_euler=(f*.22*(u<1)+.3,.4,0);z=1-.10*ss(197,200,f)-.10*ss(204,214,f);MEL.scale=(1.15+.3*(1-z),1+.3*(1-z),z)
        else:
            t=(f-217)/30
            for o,d,v,ph in CH:
                o.hide_render=False;p=c1+d*.05+V((d.x*v*1.1+.35,d.y*v*1.1-.25,abs(d.z)*v*1.3+.4))*t-V((0,0,4.9*t*t));o.hide_render=p.z<.02 and t>1.2;p.z=max(.015,p.z);o.location=p;o.rotation_euler=(ph+f*.3*(p.z>.02),ph*2+f*.2*(p.z>.02),0)
        pw=ss(197,204,f);PP.set('red',pw,.25+1.1*bump(212,217,226,250,f)+.25*math.sin(f*.8)**2);PP.set('cy',0);sk=.03*imp(217,f)+.012*imp(198,f)*(f<217)
    elif f<=400:
        op=(3.0*max(0,math.sin((f-281)*.20))+.5*math.sin(f*2.3)*max(0,math.sin((f-281)*.20)));C.jaw(25-op);C.neck(26+op*.3);snugband(op)
        for sd in'LR':
            p,ff,nn=UP[sd];hand(T,sd,p,ff,nn);curl(man,sd,8,10)
        trunk(1);PP.set('red',1-.65*ss(300,330,f),.2);PP.set('cy',1,.5+2.2*max(0,math.sin((f-281)*.20))**2)
    else:
        PP.set('red',0);PP.set('cy',0)
        gr=ss(474,488,f);pl=ss(494,512,f);op_=ss(510,516,f);fl=ss(514,526,f)
        pat=.035*abs(math.sin((f-410)*.30))*bump(412,420,460,468,f)
        a=25*(1-op_)+(op_)*(6+11*max(0,math.sin((f-516)*.55))*(1)*ss(522,530,f));C.jaw(a);C.neck(26+1.5*math.sin(f*.3)*(1-op_)+op_*(5*math.sin(f*.5)))
        bc=V((-.125,-.455,.728)).lerp(V((-.02,-.98,1.02)),pl)
        if f<494:snugband()
        else:bo.hide_render=f>560;setband(bc if f<514 else bc.lerp(V((.38,-.42,1.22)),fl),.117+.045*ss(494,498,f),.112+.06*ss(494,498,f),-24,1-ss(494,498,f),0)
        bcc=V(bo.location)
        pR=mix((-.20,-.02,.99),(-.285,-.345,.845),gr)-V((0,0,pat));fR=mix((.55,-.8,-.25),(.97,-.12,-.22),gr);nR=mix((0,-.2,-1),(-.1,0,-1),gr);u=UP['R'];hand(T,'R',mix(pR,u[0],fl),mix(fR,u[1],fl),mix(nR,u[2],fl));curl(man,'R',(14+30*gr)*(1-fl)+6*fl,12)
        g=bcc+V((.205,.055,-.02));pL=mix((.27,-.10,.70),g,gr);u=UP['L'];fL=mix((-.4,-.7,-.5),(-.92,-.3,.1),gr);nL=mix((-.8,.2,-.5),(-.25,-.1,-1),gr);hand(T,'L',mix(pL,u[0],fl),mix(fL,u[1],fl),mix(nL,u[2],fl));curl(man,'L',18+32*gr*(1-fl)-10*fl,16)
        trunk(-.2+1.9*fl);sk=.022*imp(516,f)+(.004 if f>530 else 0)
    C2.at(f,sk,focus=(-.02,-.3,.72))
if __name__=="__main__":loop(s,state,FR,OUT)
