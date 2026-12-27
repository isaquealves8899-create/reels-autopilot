import bpy,sys,os,addon_utils,importlib
D='/home/claude/bl/'
def load():
    ex=bpy.utils.user_resource('EXTENSIONS',path='user_default',create=True);p=os.path.join(ex,'mpfb')
    if not os.path.exists(p):os.symlink(D+'mpfb2/src/mpfb',p)
    m=addon_utils.enable('bl_ext.user_default.mpfb',default_set=True);print('mpfb',m)
    return importlib.import_module('bl_ext.user_default.mpfb.services')
def human(skin='middleage_caucasian_male',clothes=('male_casualsuit04','shoes04'),hair='short02',brow='eyebrow006',macro=None,skin_type='MAKESKIN'):
    S=load();HS=S.HumanService;TS=S.TargetService
    d=TS.get_default_macro_info_dict();d.update(dict(gender=1.0,age=.68,muscle=.62,weight=.55,height=.55,proportions=.6));d.update(macro or {})
    b=HS.create_human(macro_detail_dict=d);rig=HS.add_builtin_rig(b,'default')
    HS.set_character_skin(D+f'mhdata/skins/{skin}/{skin}.mhmat',b,skin_type=skin_type)
    A=D+'mhdata/';o={}
    def add(k,n,t):
        import glob
        f=glob.glob(A+f'{k}/{n}/*.mhclo')[0];o[n]=HS.add_mhclo_asset(f,b,asset_type=t,subdiv_levels=0,material_type='MAKESKIN')
    add('eyes','high-poly','Eyes')
    for k,t in(('eyelashes','Eyelashes'),('teeth','Teeth'),('tongue','Tongue')):add(k,os.listdir(A+k)[0],t)
    if brow:add('eyebrows',brow,'Eyebrows')
    if hair:add('hair',hair,'Hair')
    for c in clothes:add('clothes',c,'Clothes')
    return b,rig,o
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b,r,o=human();print(len(r.data.bones),[x.name for x in r.data.bones]);print(o.keys(),b.dimensions,[m.name for m in b.modifiers])
    bpy.ops.wm.save_as_mainfile(filepath=D+'hum.blend')
