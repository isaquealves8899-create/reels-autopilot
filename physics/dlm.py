import objaverse,sys,shutil
o=objaverse.load_objects(sys.argv[1:])
for u,p in o.items():shutil.copy(p,u[:6]+'.glb');print(u[:6],p)
