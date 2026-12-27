import gzip,json,objaverse,sys,subprocess,os,cv2,numpy as np
d=json.load(gzip.open('lvis.gz'));out=[]
for cat in sys.argv[1:]:
    A=objaverse.load_annotations(d[cat])
    for u,a in A.items():
        lic=a.get('license');
        if lic not in('cc0','by'):continue
        th=sorted(a['thumbnails']['images'],key=lambda i:abs(i['width']-400))[0]['url']
        out.append((cat,u,lic,a['name'][:26],a.get('faceCount',0),a.get('animationCount',0),a.get('likeCount',0),a['user']['username'],a['viewerUrl'],th))
out.sort(key=lambda r:(-(r[5]>0),-r[6]));json.dump(out,open('meta_'+sys.argv[1][:5]+'.json','w'))
T=[];
for i,r in enumerate(out[:32]):
    subprocess.run(['curl','-sL','-m','20','-o','t.jpg',r[9]]);im=cv2.imread('t.jpg')
    im=np.zeros((180,320,3),np.uint8) if im is None else cv2.resize(im,(320,180))
    cv2.putText(im,f'{i} {r[2]} f{r[4]//1000}k a{r[5]} L{r[6]}',(4,14),0,.45,(0,0,255),1,cv2.LINE_AA);T.append(im);print(i,r[1],r[2],r[3],r[4],r[5],r[7])
while len(T)%8:T.append(T[0]*0)
cv2.imwrite('m_'+sys.argv[1][:5]+'.jpg',np.vstack([np.hstack(T[i:i+8]) for i in range(0,len(T),8)]))
