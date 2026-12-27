"""marca Mandy dentro da cena: camisa, placa e bolinha"""
from lib import *
MK=D+'marca/'
def img(n):i=bpy.data.images.load(MK+n+'.png',check_existing=True);return i
def shirt(col=(.17,.03,.52),art='peito',cx=.60,cz=.86,w=.17):
    """decalque em coordenadas 'Generated' (nao escorrega com a pose). w = largura em metros"""
    o=[o for o in bpy.data.objects if 'casualsuit' in o.name][0];m=o.data.materials[0];n=m.node_tree;ln=n.links.new;bs=n.nodes['Principled BSDF']
    mx=[x for x in n.nodes if x.type=='MIX'][0];mx.inputs[7].default_value=(*col,1)
    xs=[v.co for v in o.data.vertices];dx=max(v.x for v in xs)-min(v.x for v in xs);dz=max(v.z for v in xs)-min(v.z for v in xs);im=img(art);asp=im.size[1]/im.size[0]
    print('camisa dx dz',round(dx,3),round(dz,3))
    tc=n.nodes.new('ShaderNodeTexCoord');sx=n.nodes.new('ShaderNodeSeparateXYZ');ln(tc.outputs['Generated'],sx.inputs[0])
    def M(op,a,b):
        q=n.nodes.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b)):
            if hasattr(v,'links'):ln(v,q.inputs[i])
            else:q.inputs[i].default_value=v
        return q.outputs[0]
    u=M('ADD',M('MULTIPLY',M('SUBTRACT',sx.outputs['X'],cx),dx/w),.5);v=M('ADD',M('MULTIPLY',M('SUBTRACT',sx.outputs['Z'],cz),dz/(w*asp)),.5)
    cb=n.nodes.new('ShaderNodeCombineXYZ');ln(u,cb.inputs[0]);ln(v,cb.inputs[1]);t=n.nodes.new('ShaderNodeTexImage');t.image=im;t.extension='CLIP';ln(cb.outputs[0],t.inputs[0])
    f=M('MULTIPLY',t.outputs['Alpha'],M('LESS_THAN',sx.outputs['Y'],.5));q=n.nodes.new('ShaderNodeMix');q.data_type='RGBA';ln(f,q.inputs[0]);ln(mx.outputs[2],q.inputs[6]);ln(t.outputs['Color'],q.inputs[7]);ln(q.outputs[2],bs.inputs['Base Color'])
def decal(name,art,w,loc,rot,parent=None):
    """adesivo plano com transparencia"""
    im=img(art);h=w*im.size[1]/im.size[0];bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.name=name;o.scale=(w,h,1);m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;t=n.nodes.new('ShaderNodeTexImage');t.image=im;b=n.nodes['Principled BSDF'];n.links.new(t.outputs['Color'],b.inputs['Base Color']);n.links.new(t.outputs['Alpha'],b.inputs['Alpha']);b.inputs['Roughness'].default_value=.8;o.data.materials.append(m)
    if parent:o.parent=parent
    return o
def bolinha(r=.11):
    """bola laranja com o M, assinatura que liga os videos de bolinha aos de fisica"""
    m=flat('bolaM',(1,.20,0),.35);o=ball('bolaM',r,(0,0,0),m,40);n=m.node_tree;ln=n.links.new;tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');ln(tc.outputs['Object'],mp.inputs[0]);k=1/(1.25*r);mp.inputs['Scale'].default_value=(k,k,k);mp.inputs['Rotation'].default_value=(0,0,0)
    sx=n.nodes.new('ShaderNodeSeparateXYZ');ln(mp.outputs[0],sx.inputs[0]);cb=n.nodes.new('ShaderNodeCombineXYZ');a=[]
    for i in(1,2):
        q=n.nodes.new('ShaderNodeMath');q.operation='ADD';q.inputs[1].default_value=.5;ln(sx.outputs[i],q.inputs[0]);ln(q.outputs[0],cb.inputs[i-1])
    t=n.nodes.new('ShaderNodeTexImage');t.image=img('m_bola');t.extension='CLIP';ln(cb.outputs[0],t.inputs[0]);q=n.nodes.new('ShaderNodeMix');q.data_type='RGBA';q.inputs[6].default_value=(1,.20,0,1);ln(t.outputs['Alpha'],q.inputs[0]);ln(t.outputs['Color'],q.inputs[7]);ln(q.outputs[2],n.nodes['Principled BSDF'].inputs['Base Color']);return o
