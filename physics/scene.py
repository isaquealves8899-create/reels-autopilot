import sys;sys.path.insert(0,'/home/claude/bl')
from base import *
import hum
bpy.ops.wm.read_factory_settings(use_empty=True)
b,rig,cl=hum.human(clothes=('male_casualsuit01','fedora01'),hair='short02',skin='middleage_caucasian_male')
s=bpy.context.scene;cyc(s);sun(s);sky(s)
rig.name='MAN';b.name='BODY'
# camisa chapada / calca
suit=cl['male_casualsuit01'];print('suit z',min(v.co.z for v in suit.data.vertices),max(v.co.z for v in suit.data.vertices),suit.dimensions)
def flat(name,c,rough=.6,sss=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;return m
shirt=flat('shirt',(1,.42,.0),.75);pants=flat('pants',(.05,.09,.28),.8);hat=flat('hat',(.72,.42,.16),.8)
suit.data.materials.clear();suit.data.materials.append(shirt);suit.data.materials.append(pants)
zs=[v.co.z for v in suit.data.vertices];H=max(zs)
wz=.565*1.0*H/ (H) * (max(v.co.z for v in b.data.vertices))
for p in suit.data.polygons:p.material_index=1 if p.center.z<wz*1.02 else 0;p.use_smooth=True
cl['fedora01'].data.materials.clear();cl['fedora01'].data.materials.append(hat)
for o in(b,suit,cl['fedora01']):
    md=o.modifiers.new('sub','SUBSURF');md.levels=0;md.render_levels=1
# jacare
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=D+'d80372.glb');new=[o for o in bpy.data.objects if o not in before]
ca=[o for o in new if o.type=='ARMATURE'][0];cm=[o for o in new if o.name.startswith('Object_150')][0];ca.name='CROC'
for o in new:
    if o.type=='MESH' and o is not cm:bpy.data.objects.remove(o)
s.frame_set(0);print('acao',ca.animation_data.action and ca.animation_data.action.name)
# congela pose do frame 0 e remove a animacao
pose={pb.name:pb.matrix_basis.copy() for pb in ca.pose.bones};ca.animation_data_clear()
for pb in ca.pose.bones:pb.matrix_basis=pose[pb.name];pb.rotation_mode='QUATERNION'
print('outros ossos',[n.name for n in ca.data.bones if not any(k in n.name for k in('eye','arm','leg','tail','spine','neck','head','finger','toe','clav','hand'))])
gi={g.index:g.name for g in cm.vertex_groups};from collections import Counter
C=Counter()
for v in cm.data.vertices:
    if v.groups:C[gi[max(v.groups,key=lambda g:g.weight).group]]+=1
print('grupos',[(k,n) for k,n in C.items() if not any(q in k for q in('eye','arm','leg','tail','spine','neck','finger'))])
# eixo da mandibula
bpy.context.view_layer.update();J=ca.pose.bones['head_jaws_skn_jnt_0_0_26'];jg=cm.vertex_groups['head_jaws_skn_jnt_0_0_26'].index
ids=[v.index for v in cm.data.vertices if any(g.group==jg and g.weight>.9 for g in v.groups)]
def tip():
    bpy.context.view_layer.update();e=cm.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();P=[e.matrix_world@m.vertices[i].co for i in ids];P.sort(key=lambda p:p.y);r=sum((V(p) for p in P[:30]),V())/30;e.to_mesh_clear();return r
b0=J.matrix_basis.copy();t0=tip();print('ponta',t0)
for ax in'XYZ':
    J.matrix_basis=b0@Matrix.Rotation(math.radians(20),4,ax);print(ax,[round(x,3) for x in tip()-t0])
J.matrix_basis=b0
bpy.ops.wm.save_as_mainfile(filepath=D+'scene0.blend')
