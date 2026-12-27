from lib import *
W,Hh,NS=[int(x) for x in sys.argv[1:4]];OUT=sys.argv[4];FR=[int(x) for x in sys.argv[5:]]
s,cr,man,cm=go(W,Hh,NS);nocroc();suit();sun(s);sky(s);light((.38,.80,0),3.0)
for o in bpy.data.objects:
    if 'short02' in o.name:o.hide_render=True
ms=importg('67b263.glb');K=.21
for o in ms:o.data.transform(Matrix.Scale(K,4));o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
H=max(ms,key=lambda o:len(o.data.vertices));H.name='HORSE';mane=[o for o in ms if o is not H][0]
import bmesh;bm=bmesh.new();bm.from_mesh(H.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004);bm.to_mesh(H.data);bm.free()
Pv=[v.co for v in H.data.vertices];tip=min(Pv,key=lambda p:p.y);print('ponta',tip,'z',min(p.z for p in Pv),max(p.z for p in Pv),'y',min(p.y for p in Pv),max(p.y for p in Pv))
print('focinho',[(round(y,2),round(min(p.z for p in Pv if abs(p.y-y)<.015),3),round(max(p.z for p in Pv if abs(p.y-y)<.015),3)) for y in[tip.y+.02*i for i in range(12)]])

PIV=V((0,.35,.25));RT=empty('RAIZ',PIV)
for o in ms:o.parent=RT;o.matrix_parent_inverse=Matrix.Translation(-PIV)
def grp(o,name,c,r,cond=None):
    g=o.vertex_groups.new(name=name)
    for v in o.data.vertices:
        d=(v.co-V(c)).length
        if d<r and (cond is None or cond(v.co)):w=1-d/r;g.add([v.index],w*w*(3-2*w),'REPLACE')
def hook(o,name,c,r,cond=None):
    grp(o,name,c,r,cond);e=empty('K'+name,(0,0,0));e.parent=RT;e.matrix_parent_inverse=Matrix.Translation(-PIV);e.location=c;bpy.context.view_layer.update();m=o.modifiers.new(name,'HOOK');m.object=e;m.vertex_group=name;m.matrix_inverse=e.matrix_world.inverted()@o.matrix_world;return e,V(c)
LIP=V((0,-.852,.482));lip,l0=hook(H,'lip',LIP,.125)
ears=[]
for n,x in(('eL',.115),('eR',-.115)):ears.append((*hook(H,n,(x,-.34,1.26),.17),1 if x>0 else -1))
print('orelha',[(round(v.co.x,2),round(v.co.y,2),round(v.co.z,2)) for v in H.data.vertices if v.co.z>1.24][:6])
# homem
M=stand(man,-.10,-1.47,-.78,168,lean=16);T=armsW(man,M,(1.1,.4,.8),(-1.1,.4,.8));initcurl(man);sp0={b.name:b.matrix_basis.copy() for b in man.pose.bones}
hats=[o for o in bpy.data.objects if 'fedora' in o.name][0];hair=[o for o in bpy.data.objects if 'short02' in o.name][0]
# chapeu rigido
bpy.context.view_layer.update();ev=hats.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(ev);me.transform(hats.matrix_world);hc=sum((v.co for v in me.vertices),V())/len(me.vertices);me.transform(Matrix.Translation(-hc));h2=bpy.data.objects.new('hat2',me);s.collection.objects.link(h2)
# cenario
grass=noisy(flat('grama',(.17,.42,.10),.95),14,.5);plane('g',400,(0,0,-.78),grass);mounts((.10,.34,.66),axis='x',z=-.8)
wood=noisy(flat('madeira',(.62,.33,.12),.8),7,.4)
for z in(.10,-.30):box('trilho',(.05,3.6,.17),(.47,1.42,z),wood,.012)
for y in(-.30,1.0,2.4):box('mourao',(.10,.12,1.35),(.42,y,-.25),wood,.012)
# corda + bastao
pk=noisy(flat('corda',(1,.0,.32),.55,.2),60,.6);cu=bpy.data.curves.new('corda','CURVE');cu.dimensions='3D';cu.bevel_depth=.0095;cu.bevel_resolution=3;sp=cu.splines.new('NURBS');N=20;sp.points.add(N-1);sp.use_cyclic_u=True;rope=bpy.data.objects.new('corda',cu);s.collection.objects.link(rope);cu.materials.append(pk)
SK=empty('BASTAO',(0,0,0));SK.rotation_mode='QUATERNION';w2=flat('bast',(.95,.75,.35),.6);b_=box('st',(.034,.034,.40),(0,0,0),w2,.008);b_.parent=SK;b_.location=(0,0,.25)
for i in range(5):
    q=box('faixa',(.037,.037,.022),(0,0,0),pk,.004);q.parent=SK;q.location=(0,0,.09+.07*i)
cu2=bpy.data.curves.new('cordao','CURVE');cu2.dimensions='3D';cu2.bevel_depth=.0085;sps=[]
for k in range(2):
    q=cu2.splines.new('NURBS');q.points.add(11);q.use_endpoint_u=True;sps.append(q)
cord=bpy.data.objects.new('cordao',cu2);s.collection.objects.link(cord);cu2.materials.append(pk)
# seringa
SY=empty('SER',(0,0,0));gl=flat('vidro',(.55,.95,1),.1,.35);me2=flat('agulha',(.8,.82,.85),.2);wh=flat('branco',(.95,.95,.97),.4)
def cyl(n,r,h,z,m,par):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=h);o=bpy.context.object;o.data.materials.append(m);o.parent=par;o.location=(0,0,z);bpy.ops.object.shade_smooth();return o
cyl('ag',.0035,.10,.05,me2,SY);cyl('cb',.012,.03,.112,wh,SY);cyl('tb',.030,.20,.225,gl,SY);cyl('ab',.048,.010,.325,wh,SY);PL=[cyl('hb',.011,.20,0,wh,SY),cyl('tp',.040,.012,0,wh,SY)]
syr=list(SY.children_recursive)
# raio x
XE=empty('XE',(0,0,0));XE.parent=RT;XE.matrix_parent_inverse=Matrix.Translation(-PIV)
P=Paint(H.data.materials[0],XE)
P.blob('n1',-.565,.690,.285,.024,38,'nerve',freq=17,wob=.05,soft=.35,side=.02);P.blob('endo',-.02,.70,.31,.030,-47,'nerve',col=(1,.80,.10),freq=17,wob=.05,soft=.35,side=.02);P.blob('brain',-.275,.965,.085,.066,20,'brain',col=(1,.75,.2),freq=9,wob=.15,side=.02);P.done()
C=Cam(s,[
 [(0,(1.05,-1.42,.70),(.0,-.93,.52),50),(40,(.92,-1.36,.64),(.0,-.92,.50),56),(95,(.86,-1.30,.60),(.0,-.90,.49),60)],
 [(96,(2.5,-1.25,.88),(0,-.84,.60),42),(180,(2.35,-1.05,.85),(0,-.80,.58),44)],
 [(181,(2.0,-.95,.80),(0,-.66,.68),46),(235,(1.9,-.62,.92),(0,-.44,.82),50),(325,(2.1,-.42,.88),(0,-.20,.76),46)],
 [(326,(2.35,-.75,.80),(.05,-.22,.66),42),(440,(2.0,-.45,.76),(.08,-.06,.63),46)],
 [(441,(1.6,-1.55,.74),(0,-.98,.56),44),(490,(2.1,-1.6,.82),(0,-1.06,.66),42),(540,(2.3,-1.5,.92),(0,-1.12,.74),42),(600,(2.5,-1.5,.95),(-.03,-1.06,.72),42)]],fst=1.6)
humans=[o for o in bpy.data.objects if o.type=='MESH' and (o.parent is man or o.name=='BODY')]
fast(s)
def ring(c,ax,rx_,rz_,tw=0):
    z=V(ax).normalized();x=z.cross(V((0,0,1))).normalized();y=z.cross(x)
    for i in range(N):
        a=2*math.pi*i/N;p=V(c)+x*rx_*math.cos(a)+y*rz_*math.sin(a);sp.points[i].co=(*p,1)
def strands(a,b,tw,amp):
    d=(b-a);z=d.normalized();x=z.cross(V((0,0,1))).normalized();y=z.cross(x)
    for k,q in enumerate(sps):
        for i in range(12):
            t=i/11;an=tw*t+math.pi*k;r=amp*(1-.85*t);p=a+d*t+x*r*math.cos(an)+y*r*math.sin(an);q.points[i].co=(*p,1)
def state(f):
    for n in P.V:P.set(n,0)
    on=(f>=20)and f<470
    # cabeca
    ti=0;yaw=0;roll=0;sh=0
    if f<96:ti=1.5*math.sin(f*.5)*(1-ss(50,80,f));roll=2.0*math.sin(f*.7)*(1-ss(45,75,f))
    elif f<470:ti=-5*ss(96,150,f)-1.0*math.sin(f*.07)
    else:
        u=f-470;ti=-6*(1-ss(470,485,f))+6*bump(486,500,512,528,f)+15*ss(528,546,f)-4*ss(556,580,f);sh=math.exp(-max(0,abs(u-22)-10)*.2)*bump(478,484,508,520,f);roll=11*sh*math.sin(f*1.25);yaw=6*sh*math.sin(f*1.25+1)
    RT.rotation_euler=(R(-ti),R(roll),R(yaw));adv=ss(528,546,f)*(1-ss(556,578,f));RT.location=PIV;bpy.context.view_layer.update();Mr=RT.matrix_world@Matrix.Translation(-PIV);RT.location=PIV+(hc+V((.0,.17,.0))-Mr@(LIP+V((0,-.03,0))))*adv;bpy.context.view_layer.update();Mr=RT.matrix_world@Matrix.Translation(-PIV)
    dro=ss(96,160,f) if f<470 else 1-ss(474,484,f)
    for e,c,sg in ears:e.location=c+V((sg*.075*dro+.012*sh*math.sin(f*2),.03*dro,-.085*dro))
    # labio
    pull=.35+.65*ss(2,14,f) if f<470 else (1-ss(466,470,f))
    wob=math.exp(-(f-470)*.13)*math.cos((f-470)*1.3)*.5 if f>=470 else 0
    tight=ss(44,84,f)*(f<470);off=V((0,-.165,-.012))*(pull+wob*.45)+V((.004*math.sin(f*1.7),0,.004*math.sin(f*2.1)))*(f<96)
    if 540<=f<=600:off=V((0,-.03,-.012))*ss(540,546,f)
    lip.location=l0+off;lip.scale=(1-.22*tight,1,1-.22*tight)
    base=Mr@(LIP+off*.62);axl=(Mr.to_3x3()@V((0,-1,.10))).normalized()
    # corda e bastao
    for o in [rope,cord]+list(SK.children_recursive):o.hide_render=not(f>=14 and f<486)
    ins=ss(18,40,f);out=ss(462,482,f)
    c=mix(base+V((.10,-.30,.02)),base,ins) if f<46 else base
    if f>=462:c=mix(base,base+V((.12,-.34,-.06)),out)
    r1=.070*(1-tight)+.041*tight
    if f>=462:r1=.041+.03*ss(456,464,f)
    ring(c,axl,r1*1.12,r1*.92)
    twist=ss(46,88,f)*4*math.pi+(.25*math.sin(f*.2) if f<470 else 0)
    dirs=V((.50,-.62,-.22)).normalized();sa=c+axl*.0+dirs*(.12*(1-.35*tight));SK.location=sa;q=V((0,0,1)).rotation_difference(dirs);SK.rotation_quaternion=q@Quaternion((0,0,1),twist)
    strands(c+dirs*r1*.75,sa+dirs*.05,twist*1.0,.030*(1-.55*tight))
    # seringa
    sv=326<=f<=440
    for o in syr:o.hide_render=not sv
    if sv:
        pt=Mr@V((.232,.04,.62));ds=V((.78,.25,.42)).normalized();dist=.34*(1-ss(334,360,f))+.34*ss(418,438,f)-.035;SY.location=pt+ds*dist;SY.rotation_euler=ds.to_track_quat('Z','Y').to_euler();pr=ss(368,408,f);PL[0].location=(0,0,.415-.11*pr);PL[1].location=(0,0,.52-.11*pr)
    if 181<=f<=325:
        ph=(f-181)*.45;P.set('n1',ss(188,206,f),1.3,ph);P.set('brain',ss(226,242,f),.4+.7*math.sin(f*.22)**2,f*.22);P.set('endo',ss(252,280,f),1.0,ph)
    # maos: L = labio, R = bastao (lado da camera)
    for b in('spine03','spine01','neck01','head'):man.pose.bones[b].matrix_basis=sp0[b]
    rel=ss(44,60,f);lt=Mr@(LIP+off);gl_=lt+V((-.085,-.125,.020))
    fL=V((.55,.80,-.12));nL=V((.80,-.55,0))
    pL=mix(gl_,V((-.33,-1.18,.62)),rel);fd=mix(fL,(.25,.35,1),rel);nn=mix(nL,(.3,.9,-.3),rel);cL=34*(1-rel)+10*rel
    if f>=96:pL=mix(V((-.33,-1.18,.60)),V((-.38,-1.16,.80)),ss(480,494,f));fd=V((.1,.25,1));nn=V((.3,.9,-.2))
    hand(T,'L',pL,fd,nn);curl(man,'L',cL,14)
    gp=sa+dirs*.24;up=ss(484,498,f);tw=.03*math.sin(twist)
    pR=mix(gp+V((.028,-.085,.030+tw)),V((.20,-1.20,.82)),up);fR=mix((-.45,.55,-.50),(.05,.25,1),up);nR=mix((-.55,.45,.35),(-.3,.9,-.2),up)
    hand(T,'R',pR,fR,nR);curl(man,'R',58*(1-up)+8*up,30*(1-up)+8)
    if up>0:wrot(man,'spine03','X',-9*up)
    if f>=500:
        dn=ss(500,516,f);hd=ss(551,560,f);w=.015*math.sin(f*.8)*hd
        for sd,x in(('L',-1),('R',1)):
            a0=(pL,fd,nn) if sd=='L' else (pR,fR,nR);ex=V((-.10,0,0))
            p=mix(mix(a0[0],V((-.10+x*.30,-1.40,.22)),dn),V((-.10+x*.165,-1.40+w,.99)),hd);ff=mix(mix(a0[1],(0,.25,-1),dn),(-x*.35,-.35,.85),hd);n2=mix(mix(a0[2],(-x*1,0,0),dn),(-x*.9,0,-.4),hd);hand(T,sd,p,ff,n2);curl(man,sd,18,10)
    # chapeu
    st=f>=548
    hats.hide_render=st;hair.hide_render=not st;h2.hide_render=not st
    if st:
        m=(Mr@(LIP+V((0,-.055,-.01))));kk=ss(548,560,f);h2.location=mix(hc,m+V((0,-.10,-.03)),1 if f>551 else ss(548,551,f));h2.rotation_euler=(R(16*kk),R(8*math.sin(f*.5)*kk),0)
    C.at(f,.012*imp(486,f)+.012*imp(548,f))
if __name__=='__main__':loop(s,state,FR,OUT)
