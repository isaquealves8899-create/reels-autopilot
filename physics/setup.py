import sys;sys.path.insert(0,'/home/claude/bl')
from base import *
JN='head_jaws_skn_jnt_0_0_26'
def go(w=360,h=494,n=16):
    bpy.ops.wm.open_mainfile(filepath=D+'scene0.blend');s=bpy.context.scene;cyc(s,w,h,n)
    O=bpy.data.objects;cr=O['CROC'];man=O['MAN'];cm=[o for o in O if o.name.startswith('Object_150')][0]
    # borboleta: ilhas pequenas acima da cabeca
    import bmesh;bm=bmesh.new();bm.from_mesh(cm.data);bm.verts.ensure_lookup_table();seen=set();kill=[]
    gi={g.index:g.name for g in cm.vertex_groups};dl=bm.verts.layers.deform.active;info=[]
    for v in bm.verts:
        if v.index in seen:continue
        st=[v];isl=[];seen.add(v.index)
        while st:
            a=st.pop();isl.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b.index not in seen:seen.add(b.index);st.append(b)
        g={gi[max(q[dl].items(),key=lambda x:x[1])[0]] for q in isl if q[dl].items()}
        info.append((len(isl),sorted(g)[:3]))
        if len(isl)<800 and any(('fly' in x.lower() or 'wing' in x.lower() or 'rootJoint' in x) for x in g):kill+=isl
    print('ilhas',sorted(info,key=lambda x:-x[0])[:14],len(info),'mata',len(kill))
    globals()['INFO']=info
    if kill:bmesh.ops.delete(bm,geom=kill,context='VERTS')
    bm.to_mesh(cm.data);bm.free()
    return s,cr,man,cm
if __name__=='__main__':
    s,cr,man,cm=go();print([ (n,g) for n,g in INFO if n<900][:80])
    M=cm.data.materials[0].node_tree;print([(n.name,n.type,getattr(n,'image',None) and n.image.size[:]) for n in M.nodes])
