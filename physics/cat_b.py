from lib import *
W,Hh,NS=[int(x) for x in sys.argv[1:4]];OUT=sys.argv[4];FR=[int(x) for x in sys.argv[5:]]
s,cr,man,cm=go(W,Hh,NS);nocroc();suit();sun(s);sky(s);light((.38,.80,0),3.1)
for o in bpy.data.objects:
    if 'short02' in o.name:o.hide_render=True
ms=importg('28d33c.glb');ao,skin=catrig(ms,'CAT');K=.35;ao.scale=(K,)*3
def dup(ao,ms,n):
    a=ao.copy();a.data=ao.data.copy();a.name=n;s.collection.objects.link(a);r=[]
    for o in ms:
        c=o.copy();s.collection.objects.link(c);c.parent=a;r.append(c)
        for m in c.modifiers:
            if m.type=='ARMATURE':m.object=a
    return a,r
mum,mumM=dup(ao,ms,'MUM');kit,kitM=dup(ao,ms,'KIT')
M=stand(man,-.47,-.12,-.82,90,lean=22);T=armsW(man,M);initcurl(man);sp0={b.name:b.matrix_basis.copy() for b in man.pose.bones}
table=box('mesa',(1.15,2.1,.07),(0,0,-.036),noisy(flat('mesa',(.0,.40,.46),.55),3,.05),.02);pes=flat('pe',(.9,.9,.92),.5)
for x in(-.45,.45):
    for y in(-.9,.9):box('p',(.06,.06,.8),(x,y,-.45),pes)
grass=noisy(flat('grama',(.17,.42,.10),.95),14,.5);plane('g',400,(0,0,-.82),grass);g2=plane('g2',60,(0,0,0),grass);mounts((.10,.34,.66),axis='x',z=-.8)
# prendedor grande
pk=flat('clip',(1,.0,.30),.35,.15);mt=flat('metal',(.75,.77,.8),.25);mt.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
CL=empty('CLIP',(0,0,0));JA=[]
for sg in(1,-1):
    j=empty('J',(0,0,0));j.parent=CL;a=box('ja',(.075,.012,.075),(0,0,0),pk,.004);a.parent=j;a.location=(0,.010*sg,-.002);h=box('jh',(.045,.006,.075),(0,0,0),mt,.002);h.parent=j;h.location=(0,.016*sg,.062);h.rotation_euler=(R(-14*sg),0,0);JA.append((j,sg))
def clip(loc,rot,op):
    CL.location=loc;CL.rotation_euler=rot
    for j,sg in JA:j.rotation_euler=(R(op*sg),0,0)
NAPE=V((0,-.50,max(v.co.z for v in skin.data.vertices if abs(v.co.x)<.05 and abs(v.co.y+.5)<.05)))
# raio x
XE=empty('XE',(0,0,0));P=Paint(skin.data.materials[0],XE)
P.blob('spine',.02,.271,.21,.017,7,'nerve',freq=20,wob=.05,soft=.35,side=.01);P.blob('neck',-.235,.291,.066,.017,-22,'nerve',freq=9,wob=.05,soft=.35,side=.01);P.blob('brain',-.288,.307,.034,.026,0,'brain',col=(.3,.95,1),freq=16,wob=.2,side=.01);P.done()
STAND={};LIMP=dict(sp1=-6,sp2=-6,neck=6,head=16,faL=-30,faR=-22,fbL=-35,fbR=-40,baL=-45,baR=-38,bbL=50,bbR=45,t0=-60,t1=-40,t2=-30,t3=-25,t4=-20)
def pose(a,d):
    for b in a.pose.bones:
        if b.name in d:rx(a,b.name,d[b.name])
        else:b.rotation_mode='QUATERNION';b.rotation_quaternion=(1,0,0,0)
def blend(a,b,t):return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in set(a)|set(b)}
def idle(f):return dict(t0=6*math.sin(f*.12),t1=9*math.sin(f*.12-.5),t2=12*math.sin(f*.12-1),t3=14*math.sin(f*.12-1.5),t4=16*math.sin(f*.12-2),head=4*math.sin(f*.09),neck=-3*math.sin(f*.09))
def put(a,roll,y=0,x=0,k=K):
    z=.238*(1-ss(0,1,roll))+.078*ss(0,1,roll);a.location=(x,y,z+.05*math.sin(math.pi*roll)*0);a.rotation_euler=(0,R(-84*roll),0)
def nape_world(a):return a.matrix_world@(a.pose.bones['neck'].matrix@a.data.bones['neck'].matrix_local.inverted()@NAPE)
def show(L,v):
    for o in L:o.hide_render=not v
humans=[o for o in bpy.data.objects if o.type=='MESH' and (o.parent is man or o.name=='BODY')]
C=Cam(s,[
 [(0,(1.02,-.72,.50),(-.05,-.16,.34),46),(24,(.86,-.62,.47),(-.03,-.20,.34),52),(48,(.80,-.55,.45),(-.02,-.20,.33),54),(84,(1.15,-.70,.52),(-.05,-.10,.34),46)],
 [(85,(1.55,-.55,.62),(-.12,-.02,.34),44),(112,(1.45,-.42,.55),(-.10,.0,.26),46),(165,(1.15,-.25,.45),(-.02,.02,.16),46)],
 [(166,(.95,-.30,.42),(0,-.08,.27),46),(230,(.80,-.36,.38),(0,-.16,.29),52),(300,(.72,-.34,.36),(0,-.20,.30),58)],
 [(301,(1.7,-1.15,.52),(0,-.42,.30),44),(440,(1.65,-1.95,.45),(0,-1.28,.28),45)],
 [(441,(1.10,-.45,.50),(-.03,-.05,.20),46),(478,(.95,-.35,.45),(-.02,-.08,.18),48),(510,(1.45,-.6,.58),(-.12,-.06,.38),44),(600,(1.85,-.8,.66),(-.2,-.05,.42),42)]],fst=1.6)
fast(s)
def state(f):
    show(ms,not(301<=f<=440));show(mumM+kitM,301<=f<=440);show(humans,not(301<=f<=440) and not(166<=f<=300));show([o for o in humans if 'short02' in o.name],False)
    for o in list(CL.children_recursive):o.hide_render=301<=f<=440
    g2.hide_render=not(301<=f<=440);table.hide_render=301<=f<=440
    for o in bpy.data.objects:
        if o.name[:2] in('p','p.'):o.hide_render=301<=f<=440
    for n in P.V:P.set(n,0)
    # ------ gato
    if f<=84:
        k=ss(24,30,f);pose(ao,blend(idle(f),dict(t0=-8,t1=-6,head=5,neck=-4),k));put(ao,0)
    elif f<=165:
        k=ss(94,112,f);pose(ao,blend(dict(t0=-8,t1=-6,head=5,neck=-4),LIMP,ss(90,112,f)));put(ao,k*k*.5+k*.5);ao.location.x=.05*k
        if f>112:ao.location.z+=.012*abs(math.sin((f-112)*.6))*math.exp(-(f-112)*.22)
    elif f<=300:
        k=ss(262,296,f)*.55;pose(ao,blend(dict(t0=-8,t1=-6,head=5,neck=-4),dict(head=9,neck=2,t0=-60,t1=-35,t2=-25),ss(236,270,f)));put(ao,0)
    elif f>440:
        u=ss(482,494,f);sh=math.exp(-max(0,f-494)*.10)*(f>494)
        pose(ao,blend(LIMP,{**idle(f),'faL':8*sh*math.sin(f*1.4),'head':10*sh*math.sin(f*1.9)+idle(f)['head'],'neck':8*sh*math.sin(f*1.7)},u));put(ao,1-u);ao.location.x=.05*(1-u);ao.location.z+=.24*math.sin(math.pi*u)*(u<1)
        if f>494:ao.rotation_euler=(R(0),R(7*sh*math.sin(f*2.0)),R(-28*ss(520,548,f)))
    if 301<=f<=440:
        g=(f-301);y=-g*.0065;w=g*.26;A=22;pose(mum,dict(faL=A*math.sin(w),fbL=14*max(0,math.cos(w)),faR=-A*math.sin(w),fbR=14*max(0,-math.cos(w)),baL=-A*math.sin(w+.5),bbL=-12*max(0,-math.cos(w+.5)),baR=A*math.sin(w+.5),bbR=-12*max(0,math.cos(w+.5)),neck=-6+2*math.sin(w*2),head=2,t0=10*math.sin(w*.5),t1=8*math.sin(w*.5-.6),t2=8*math.sin(w*.5-1.2)))
        k2=.62;mum.scale=(k2,)*3;mum.location=(0,y,.68*k2-.0+.006*math.sin(w*2)-.0);mum.rotation_euler=(0,0,0)
        pose(kit,{**LIMP,'head':28,'neck':14,'sp1':-16,'sp2':-14,'t0':-75});k3=.24;kit.scale=(k3,)*3;ro=Euler((R(-58+5*math.sin(w)),R(4*math.sin(w*.5)),0)).to_matrix()
        bpy.context.view_layer.update();h=mum.pose.bones['head'];mouth=mum.matrix_world@(h.matrix@mum.data.bones['head'].matrix_local.inverted()@V((0,-.985,.03)));kit.rotation_euler=ro.to_euler();kit.location=mouth-ro@(V((0,-.52,.235))*k3)
    # ------ prendedor
    bpy.context.view_layer.update();nw=nape_world(ao);roll=ao.rotation_euler[1]
    if f<=84:
        op=16*(1-ss(22,26,f));p=mix(V((.02,-.32,.60)),nw+V((0,0,.024)),ss(2,20,f));clip(p,(0,0,R(8*(1-ss(4,20,f)))),op)
    elif f<=440:clip(nw+Euler((0,roll,0)).to_matrix()@V((0,0,.024)),(0,roll,0),0)
    else:
        l=ss(470,482,f);b0=nw+Euler((0,roll,0)).to_matrix()@V((0,0,.024))
        if f==470 or not hasattr(state,'b'):state.b=(b0.copy(),roll)
        if f>=470:b0,rr=state.b
        else:rr=roll
        clip(mix(b0,V((-.16,-.34,.62)),l),(0,rr*(1-l),0),14*ss(464,469,f))
    # ------ raio x
    if 166<=f<=300:
        a=ss(180,196,f);ph=(f-166)*.42;P.set('spine',a*ss(196,214,f),1.2,-ph);P.set('neck',a,1.4,ph);P.set('brain',ss(204,220,f),.5+.5*math.sin(f*.25)**2,f*.2)
    # ------ maos
    for b in('spine03','spine01','neck01','head'):man.pose.bones[b].matrix_basis=sp0[b]
    cp=CL.location.copy();fR=V((.78,.10,-.62));nR=V((-.60,0,-.80));hold=cp+V((-.150,-.012,.155))
    if f<=84:
        rel=ss(32,46,f);hand(T,'R',mix(hold,(-.30,-.42,.62),rel),mix(fR,(.4,-.2,.9),rel),mix(nR,(.9,0,-.3),rel));curl(man,'R',30-14*rel,16)
        q=ss(30,46,f);hand(T,'L',mix((-.13,.15,.34),(-.28,.30,.60),q),mix((.75,-.35,-.35),(.4,.2,.9),q),mix((-.2,0,-1),(.9,0,-.3),q));curl(man,'L',22)
    elif f<=440:
        w=.02*math.sin(f*.3);hand(T,'R',(-.24,-.40,.58+w),(.35,-.2,1),(1,0,-.3));hand(T,'L',(-.24,.24,.58-w),(.35,.2,1),(1,0,-.3));curl(man,'R',8);curl(man,'L',8)
        if f>94:wrot(man,'spine03','X',12*ss(100,130,f));wrot(man,'head','X',8*ss(100,130,f))
    else:
        a=ss(441,462,f);rel=ss(482,496,f);hand(T,'R',mix(mix((-.24,-.40,.56),hold,a),(-.34,-.44,.74),rel),mix(mix((.35,-.2,1),fR,a),(.1,-.3,1),rel),mix(mix((1,0,-.3),nR,a),(1,0,-.1),rel));curl(man,'R',8+22*a*(1-rel),10)
        hand(T,'L',mix((-.24,.24,.56),(-.34,.36,.78),rel),mix((.35,.2,1),(.1,.3,1),rel),(1,0,-.2));curl(man,'L',8)
        wrot(man,'spine03','X',10*(1-rel)-10*rel)
    if f>482:clip(CL.location,(0,0,0),0);clip((-.21,-.40,.88) if f>=496 else mix(CL.location,(-.21,-.40,.88),ss(482,496,f)),(0,0,0),4)
    C.at(f,.018*imp(25,f)*(f<60)+.014*imp(110,f)*(f<150),focus=(0,-.15,.28) if f<=300 else((0,-.45-max(0,(f-301))*.0065,.3) if f<=440 else (0,-.1,.22)))
if __name__=="__main__":loop(s,state,FR,OUT)
