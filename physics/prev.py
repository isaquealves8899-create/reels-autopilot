import bpy,sys,math,mathutils,os
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=420;s.render.resolution_y=320
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.4,.65,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3;l.rotation_euler=(.7,.3,.5);s.collection.objects.link(l);return s
for f in sys.argv[1:]:
    s=reset();bpy.ops.import_scene.gltf(filepath=f);bpy.context.view_layer.update()
    ms=[o for o in s.objects if o.type=='MESH'];ar=[o for o in s.objects if o.type=='ARMATURE']
    P=[o.matrix_world@mathutils.Vector(c) for o in ms for c in o.bound_box];mn=[min(p[i] for p in P) for i in range(3)];mx=[max(p[i] for p in P) for i in range(3)]
    print(f,len(ms),'v',sum(len(o.data.vertices) for o in ms),'dim',[round(b-a,2) for a,b in zip(mn,mx)],'arm',[(a.name,len(a.data.bones)) for a in ar],'act',[(a.name,[round(x) for x in a.frame_range]) for a in bpy.data.actions][:4])
    for a in ar:print('  ossos',[b.name for b in a.data.bones][:60])
    c=mathutils.Vector([(a+b)/2 for a,b in zip(mn,mx)]);R=max(b-a for a,b in zip(mn,mx))
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.clip_end=R*20;cam.data.clip_start=R/1000
    d=mathutils.Vector((1,-1.3,.6)).normalized()*R*1.5;cam.location=c+d;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();s.render.filepath=os.path.abspath(f[:-4]+'.png');bpy.ops.render.render(write_still=True)
