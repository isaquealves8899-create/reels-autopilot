import bpy,math,os
from mathutils import Vector as V,Matrix,Quaternion,Euler
D='/home/claude/bl/'
def cyc(s,w=360,h=494,n=16):
    s.render.engine='CYCLES';s.cycles.samples=n;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.transmission_bounces=4;s.cycles.transparent_max_bounces=8;s.view_settings.view_transform='Standard';s.render.use_persistent_data=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.05
def cam(s,loc,tgt,lens=50):
    c=s.camera or bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))
    if c.name not in s.collection.objects:s.collection.objects.link(c)
    s.camera=c;c.location=V(loc);c.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;return c
def sun(s,e=3.5,r=(.75,.15,.6)):
    l=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));l.data.energy=e;l.data.angle=.03;l.rotation_euler=r;s.collection.objects.link(l);return l
def sky(s,top=(.0,.22,.95),bot=(.35,.75,1),amb=.9):
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree;bg=n.nodes['Background'];tc=n.nodes.new('ShaderNodeTexCoord');sp=n.nodes.new('ShaderNodeSeparateXYZ');r=n.nodes.new('ShaderNodeValToRGB');n.links.new(tc.outputs['Generated'],sp.inputs[0]);n.links.new(sp.outputs['Z'],r.inputs[0]);n.links.new(r.outputs[0],bg.inputs[0]);r.color_ramp.elements[0].position=.0;r.color_ramp.elements[0].color=(*bot,1);r.color_ramp.elements[1].position=.45;r.color_ramp.elements[1].color=(*top,1)
    mx=n.nodes.new('ShaderNodeBackground');mx.inputs[0].default_value=(.75,.85,1,1);mx.inputs[1].default_value=amb;lp=n.nodes.new('ShaderNodeLightPath');m=n.nodes.new('ShaderNodeMixShader');n.links.new(lp.outputs['Is Camera Ray'],m.inputs[0]);n.links.new(mx.outputs[0],m.inputs[1]);n.links.new(bg.outputs[0],m.inputs[2]);n.links.new(m.outputs[0],n.nodes['World Output'].inputs[0])
def still(s,f):s.render.filepath=D+f;s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
