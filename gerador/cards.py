import math,random,sys,json
from pathlib import Path
R=random.Random
W,H=1080,1350
def rot(x,y,a,k=1,inner='',sx=1):return f"<g transform='translate({x:.1f},{y:.1f}) rotate({a:.1f}) scale({k*sx:.3f},{k:.3f})'>{inner}</g>"
# ---------- papel rasgado
def torn(w,h,seed,j=9,step=13,flat_sides=False):
    r=R(seed);P=[];n=[0]
    def walk(L):
        v=0;o=[]
        for i in range(int(L/step)+1):
            v=v*.80+r.uniform(-1,1)*j*.62;o.append(v+r.uniform(-1,1)*j*.28)
        return o
    a=walk(w);P+=[(-w/2+i*step,-h/2+v) for i,v in enumerate(a)]
    s=.25 if flat_sides else 1
    a=walk(h);P+=[(w/2+v*s,-h/2+i*step) for i,v in enumerate(a)]
    a=walk(w);P+=[(w/2-i*step,h/2+v) for i,v in enumerate(a)]
    a=walk(h);P+=[(-w/2+v*s,h/2-i*step) for i,v in enumerate(a)]
    return P
def path(P):return 'M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in P)+'Z'
def paper(x,y,w,h,a,col,seed,g=.55):
    P=torn(w,h,seed);r=R(seed+5);O=[(px*(1+ (9+r.uniform(0,9))/w),py*(1+(12+r.uniform(0,13))/h)) for px,py in P]
    return rot(x,y,a,1,f"<path d='{path(O)}' fill='#fffdfa' filter='url(#sh)'/><path d='{path(P)}' fill='{col}'/><path d='{path(P)}' fill='#fff' filter='url(#grain)' opacity='{g}'/>")
def tape(x,y,a,col,dot,w=92,h=170,kind='flor'):
    r=R(3);z=[]
    for i in range(10):z.append((-w/2+i*w/9,-h/2+(5 if i%2 else -2)))
    for i in range(10):z.append((w/2-i*w/9,h/2+(-5 if i%2 else 2)))
    d=''
    for iy in range(6):
        for ix in range(3):
            px=-w/2+18+ix*28+(iy%2)*9;py=-h/2+20+iy*27
            if px>w/2-10:continue
            d+=''.join(f"<circle cx='{px+5.5*math.cos(k*1.257):.1f}' cy='{py+5.5*math.sin(k*1.257):.1f}' r='4' fill='{dot}'/>" for k in range(5))+f"<circle cx='{px}' cy='{py}' r='3' fill='#fff7e0'/>"
    return rot(x,y,a,1,f"<path d='{path(z)}' fill='{col}' opacity='.93' filter='url(#shs)'/>{d}<rect x='{-w/2}' y='{-h/2}' width='{w}' height='{h}' fill='url(#gloss)' opacity='.35'/>")
# ---------- botanica
def leafp(L,wd):return f"M0 0 C{wd} {-L*.25} {wd*.9} {-L*.7} 0 {-L} C{-wd*.9} {-L*.7} {-wd} {-L*.25} 0 0Z"
def leaf(L,wd,c1,c2,vein='#ffffff'):return f"<path d='{leafp(L,wd)}' fill='{c1}'/><path d='M0 0 C{wd} {-L*.25} {wd*.9} {-L*.7} 0 {-L} Z' fill='{c2}' opacity='.75'/><path d='M0 0 L0 {-L*.92}' stroke='{vein}' stroke-opacity='.35' stroke-width='1.6'/>"
def sprig(n,L,c1,c2,seed=1,ll=64,lw=22,round_=False,bend=.0,stem='#5d6f4a'):
    r=R(seed);s=f"<path d='M0 0 Q{bend*L*.5} {-L*.5} {bend*L} {-L}' fill='none' stroke='{stem}' stroke-width='4.5' stroke-linecap='round'/>"
    for i in range(n):
        t=.12+.86*i/(n-1);x=2*(1-t)*t*bend*L*.5+t*t*bend*L;y=-t*L;k=1.05-.5*t
        for sd in(1,-1):s+=rot(x,y+sd*5,sd*(58-22*t)+r.uniform(-9,9),k*r.uniform(.9,1.1),leaf(ll,lw*(1.5 if round_ else 1),c1,c2))
    return s+rot(bend*L,-L,bend*30,.55,leaf(ll,lw,c1,c2))
def tulip(L,c1,c2,c3,bend=.1,lc=('#6f8a55','#55703f')):
    s=f"<path d='M0 0 Q0 {-L*.5} {bend*L} {-L}' fill='none' stroke='{lc[1]}' stroke-width='8' stroke-linecap='round'/>"+rot(0,-L*.06,-24,1,leaf(L*.62,30,*lc))+rot(0,-L*.03,20,1,leaf(L*.52,26,*lc))
    f=f"<path d='M-34 -62 C-56 -20 -34 14 0 14 C34 14 56 -20 34 -62 C24 -48 14 -40 0 -78 C-14 -40 -24 -48 -34 -62Z' fill='{c1}'/><path d='M-34 -62 C-56 -20 -34 14 0 14 C-22 -8 -26 -38 -34 -62Z' fill='{c2}'/><path d='M34 -62 C56 -20 34 14 0 14 C22 -8 26 -38 34 -62Z' fill='{c3}'/><path d='M0 -78 C-20 -40 -16 -4 0 12 C16 -4 20 -40 0 -78Z' fill='#fff' opacity='.20'/>"
    return s+rot(bend*L,-L,bend*70,1,f)
def daisy(rad,n,c1,c2,core,core2,seed=2,layers=2):
    r=R(seed);s=''
    for l in range(layers):
        for i in range(n):
            a=360*i/n+(180/n)*l+r.uniform(-4,4);L=rad*(1-.14*l)*r.uniform(.93,1.05);w=rad*math.pi/n*1.05
            s+=rot(0,0,a,1,f"<path d='{leafp(L,w)}' fill='{c1 if l else c2}'/><path d='M0 0 L0 {-L*.85}' stroke='{c2}' stroke-width='2' opacity='.7'/>")
    q=rad*.34;s+=f"<circle r='{q}' fill='{core}'/>"
    for i in range(90):
        t=i*2.39996;p=q*.95*math.sqrt(i/90);s+=f"<circle cx='{p*math.cos(t):.1f}' cy='{p*math.sin(t):.1f}' r='{q*.075:.1f}' fill='{core2}'/>"
    return s
def rose(rad,c,seed=1):
    r=R(seed);s=''
    for k,(q,n) in enumerate([(1,7),(.80,6),(.60,5),(.40,4),(.22,3)]):
        for i in range(n):
            a=360*i/n+k*37+r.uniform(-6,6);d=rad*q*.52;e=rad*q*.56
            s+=rot(0,0,a,1,f"<ellipse cx='0' cy='{-d:.1f}' rx='{e:.1f}' ry='{e*.82:.1f}' fill='{c[min(k,len(c)-1)]}'/><path d='M{-e*.8:.1f} {-d-e*.42:.1f} Q0 {-d-e*1.0:.1f} {e*.8:.1f} {-d-e*.42:.1f}' fill='none' stroke='#fff' stroke-opacity='.45' stroke-width='2.4'/>")
    return s+f"<path d='M-7 2 Q0 -11 8 -1 Q3 9 -4 6' fill='none' stroke='{c[0]}' stroke-width='3'/>"
def lavender(L,c,seed=1,bend=.1):
    r=R(seed);s=f"<path d='M0 0 Q0 {-L*.5} {bend*L} {-L}' fill='none' stroke='#7c8f77' stroke-width='4.5' stroke-linecap='round'/>"+rot(0,-L*.08,-26,1,leaf(L*.36,9,'#8ba084','#718869'))+rot(0,-L*.05,22,1,leaf(L*.30,8,'#8ba084','#718869'))
    for i in range(13):
        t=.48+.54*i/12;x=t*t*bend*L;y=-t*L;k=1.15-.75*(i/12)
        for sd in(-1,-.35,.35,1):s+=rot(x,y,sd*62+r.uniform(-10,10),k,f"<ellipse cx='0' cy='-13' rx='7.5' ry='14' fill='{r.choice(c)}'/>")
    return s
def pine(L,seed=1,bend=.12,c=('#2f5d43','#3f7655','#25493a','#5b8e6b')):
    r=R(seed);s=f"<path d='M0 0 Q0 {-L*.5} {bend*L} {-L}' fill='none' stroke='#6b4a33' stroke-width='6' stroke-linecap='round'/>"
    def needles(x0,y0,ang,l,n):
        q=''
        for i in range(n):
            t=i/n;q+=''.join(f"<path d='M0 {-t*l:.1f} l{sd*(17+15*(1-t))*r.uniform(.85,1.15):.1f} {-(22+16*(1-t))*r.uniform(.85,1.15):.1f}' stroke='{r.choice(c)}' stroke-width='3' stroke-linecap='round'/>" for sd in(1,-1))
        return rot(x0,y0,ang,1,f"<path d='M0 0 V{-l}' stroke='#6b4a33' stroke-width='3.5'/>"+q)
    for i in range(6):
        t=.12+.7*i/5;x=t*t*bend*L;sd=1 if i%2 else -1;s+=needles(x,-t*L,sd*46,L*.42*(1-.5*t),22)
    return s+needles(bend*L*.45,-L*.62,bend*70,L*.42,26)
def berries(k=1):return ''.join(f"<circle cx='{x*k}' cy='{y*k}' r='{15*k}' fill='#b3202c'/><circle cx='{(x-5)*k}' cy='{(y-5)*k}' r='{4*k}' fill='#fff' opacity='.7'/>" for x,y in((-14,4),(14,8),(1,-18)))
def cup():
    return ("<ellipse cx='0' cy='92' rx='150' ry='26' fill='#fff' filter='url(#shs)'/><ellipse cx='0' cy='88' rx='118' ry='17' fill='#efe6da'/><path d='M92 -22 C160 -30 156 56 76 50' fill='none' stroke='#fffdf8' stroke-width='18'/><path d='M-100 -46 C-100 50 -62 88 0 88 C62 88 100 50 100 -46Z' fill='#fffdf8'/><path d='M40 -46 C44 40 26 76 0 88 C62 88 100 50 100 -46Z' fill='#e9dccb' opacity='.6'/><ellipse cx='0' cy='-46' rx='100' ry='25' fill='#f4eadc'/><ellipse cx='0' cy='-43' rx='87' ry='19' fill='#8a5a37'/><path d='M0 -34 C-26 -46 -16 -58 0 -49 C16 -58 26 -46 0 -34Z' fill='#f1d9b8'/>"
     +''.join(f"<path d='M{x} -84 q-22 -32 0 -62 t0 -58' fill='none' stroke='#fff' stroke-width='9' stroke-linecap='round' opacity='.55' filter='url(#b4)'/>" for x in(-32,8,46)))
def moon(rad,c1='#fff1c4',c2=''):return f"<circle r='{rad*1.6}' fill='{c1}' opacity='.20' filter='url(#b40)'/><mask id='mm'><rect x='-300' y='-300' width='600' height='600' fill='#fff'/><circle cx='{rad*.46}' cy='{-rad*.12}' r='{rad*.86}' fill='#000'/></mask><circle r='{rad}' fill='{c1}' mask='url(#mm)'/>"
def star(s,c='#ffe9a8'):return f"<path d='M0 {-s} Q{s*.12} {-s*.12} {s} 0 Q{s*.12} {s*.12} 0 {s} Q{-s*.12} {s*.12} {-s} 0 Q{-s*.12} {-s*.12} 0 {-s}Z' fill='{c}'/>"
def shadowleaf(x,y,a,k,op=.16,c='#7a4b45'):return f"<g opacity='{op}' filter='url(#b14)'>"+rot(x,y,a,k,sprig(9,620,c,c,4,170,46,stem=c))+"</g>"
def folds(c1,c2):return f"<g filter='url(#b40)'><path d='M-80 -60 H620 C380 40 260 120 -80 420Z' fill='{c1}' opacity='.85'/><path d='M1180 1400 V930 C980 1080 860 1180 640 1400Z' fill='{c1}' opacity='.7'/><path d='M640 -40 C380 90 250 180 -60 470' fill='none' stroke='{c2}' stroke-width='34' opacity='.5'/><path d='M620 1420 C850 1190 980 1080 1160 930' fill='none' stroke='{c2}' stroke-width='34' opacity='.45'/></g>"
DEFS="""<defs><filter id='sh' x='-20%' y='-20%' width='140%' height='150%'><feDropShadow dx='3' dy='14' stdDeviation='14' flood-color='#3a201c' flood-opacity='.28'/></filter><filter id='shs' x='-30%' y='-30%' width='160%' height='170%'><feDropShadow dx='2' dy='6' stdDeviation='6' flood-color='#3a201c' flood-opacity='.25'/></filter>
<filter id='b4' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='4'/></filter><filter id='b14' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='13'/></filter><filter id='b40' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='38'/></filter>
<filter id='grain' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='.035 .05' numOctaves='5' seed='7'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  1.6 0 0 0 -.62'/><feComposite in2='SourceAlpha' operator='in'/></filter>
<filter id='wc' x='-20%' y='-20%' width='140%' height='140%'><feTurbulence type='fractalNoise' baseFrequency='.022' numOctaves='3' seed='3' result='n'/><feDisplacementMap in='SourceGraphic' in2='n' scale='7' result='d'/><feColorMatrix in='n' values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 1.1 0 0 -.50' result='w'/><feComposite in='w' in2='d' operator='in' result='t'/><feMerge result='m'><feMergeNode in='d'/><feMergeNode in='t'/></feMerge><feDropShadow in='m' dx='3' dy='7' stdDeviation='5' flood-color='#2a1a14' flood-opacity='.22'/></filter>
<linearGradient id='gloss'><stop offset='0' stop-color='#fff' stop-opacity='.0'/><stop offset='.35' stop-color='#fff' stop-opacity='.7'/><stop offset='.7' stop-color='#fff' stop-opacity='0'/></linearGradient></defs>"""
def text(lines,x,y,a,fs,lh,c,font='Forum'):
    n=len(lines);return rot(x,y,a,1,''.join(f"<text x='0' y='{(i-(n-1)/2)*lh+fs*.32:.1f}' text-anchor='middle' font-family='{font}' font-size='{fs}' fill='{c}' stroke='{c}' stroke-width='1.1'>{l}</text>" for i,l in enumerate(lines)))
def title(l1,l2,c,fs,x1,y1,x2,y2,font='Great Vibes',fs2=None):
    s=f"<text x='{x1}' y='{y1}' font-family='{font}' font-size='{fs}' fill='{c}' text-anchor='middle'>{l1}</text>"
    return s+(f"<text x='{x2}' y='{y2}' font-family='{font}' font-size='{fs2 or fs}' fill='{c}' text-anchor='middle'>{l2}</text>" if l2 else '')
def sign(c,op=.6):return f"<g opacity='{op}'><text x='540' y='1322' text-anchor='middle' font-family='Forum' font-size='27' letter-spacing='7' fill='{c}'>Mandy</text></g>"
def wc(s):return f"<g filter='url(#wc)'>{s}</g>"
def stars(seed,n,c,ymax=1350):
    r=R(seed);return ''.join(f"<circle cx='{r.uniform(0,W):.0f}' cy='{r.uniform(0,ymax):.0f}' r='{r.uniform(1,3.2):.1f}' fill='{c}' opacity='{r.uniform(.3,.95):.2f}'/>" for _ in range(n))
C={}
P1=('#f29aa6','#e47e8f','#f7b4bb')
C['good_morning_1']=f"<rect width='{W}' height='{H}' fill='#f9d9dd'/>{folds('#fdecee','#eebcc4')}"+paper(540,500,930,560,-3.2,'#f3e3d6',11)+text(['May your morning','be blessed and your','heart be full of joy'],590,480,-3.2,84,106,'#2b1d1a')+tape(520,215,4,'#f4a8b0','#fbdadd')+wc(rot(118,925,-3,1.0,rot(0,0,-14,.86,tulip(300,*P1,bend=-.05))+rot(14,0,20,.80,tulip(250,'#f6b7a4','#ec9f8a','#fbcabb',bend=.10))+tulip(400,*P1,bend=-.02)))+wc(rot(925,300,38,.95,sprig(5,190,'#7f9a63','#5f7b48',3,74,22)))+title('Good','Morning','#1d1413',205,425,1000,625,1215)+sign('#5a3a38')
Y=('#f6b92f','#e89a18')
C['good_afternoon_1']=f"<rect width='{W}' height='{H}' fill='#f7e7c4'/>{folds('#fdf5df','#e9cf97')}{shadowleaf(1130,1010,-38,1.35,.15,'#9a7430')}"+paper(540,520,930,560,2.4,'#fffaf0',23)+text(['Take a deep breath.','The best part of your','day may still be ahead'],540,530,2.4,84,106,'#33240f')+tape(560,235,-5,'#e9b44c','#fbe6b8')+wc(rot(150,300,-30,1,sprig(5,210,'#8a9a55','#6c7d3c',5,80,25)+'')+rot(128,262,0,1,daisy(128,17,*Y,'#5b3516','#8a5a2a',4)))+wc(rot(945,790,140,.9,sprig(5,200,'#8a9a55','#6c7d3c',8,80,25))+rot(958,772,0,.84,daisy(120,16,*Y,'#5b3516','#8a5a2a',9)))+rot(895,1130,0,.92,cup())+title('Good','Afternoon','#3a2408',200,290,1000,400,1210,fs2=178)+sign('#6b4c1c')
V=['#a48ad4','#8a6cc4','#c3aee6','#7758b3']
C['good_night_1']=f"<defs><linearGradient id='nt' x2='0' y2='1'><stop offset='0' stop-color='#1b2350'/><stop offset='.6' stop-color='#3a3a7c'/><stop offset='1' stop-color='#6d5a9e'/></linearGradient></defs><rect width='{W}' height='{H}' fill='url(#nt)'/>{stars(5,150,'#fff')}"+rot(850,165,-18,1,moon(92))+''.join(rot(x,y,0,1,star(k)) for x,y,k in((250,130,26),(420,72,14),(1010,330,16),(96,250,14),(655,120,15)))+paper(540,540,920,530,-2.4,'#ece6f3',31)+text(['Let go of today.','Rest your heart, and','wake up to new blessings'],525,548,-2.4,78,106,'#251d42')+tape(300,300,-9,'#b7a3dd','#e6dcf6')+wc(rot(925,1215,8,1.0,rot(0,0,-20,.9,lavender(400,V,1,-.06))+rot(6,0,15,.88,lavender(380,V,2,.10))+lavender(430,V,3,.02)))+title('Good','Night','#fff6df',192,330,1035,500,1225)+sign('#fff',.7)
def snow(seed,n):
    r=R(seed);return ''.join(f"<circle cx='{r.uniform(0,W):.0f}' cy='{r.uniform(0,H):.0f}' r='{r.uniform(2,8):.1f}' fill='#fff' opacity='{r.uniform(.25,.8):.2f}'/>" for _ in range(n))
def garland(y=0,seed=1):
    s=''
    for i,x in enumerate(range(-40,1160,118)):s+=rot(x,y+26*math.sin(x/170),(96 if i%2 else 82),.78,pine(240,seed+i,.05))
    return s
C['christmas_eve_night']=f"<defs><radialGradient id='ce' cx='.5' cy='.35' r='.9'><stop offset='0' stop-color='#24563f'/><stop offset='1' stop-color='#0f2d22'/></radialGradient></defs><rect width='{W}' height='{H}' fill='url(#ce)'/>{snow(4,70)}"+paper(540,560,920,560,-2.2,'#f6eddc',41)+text(['May your home be filled','with peace, warmth','and love tonight'],540,535,-2.2,84,108,'#1f2e25')+wc(garland(70,3)+''.join(rot(x,y,0,1,berries(1.1)) for x,y in((150,125),(470,88),(800,122))))+''.join(f"<circle cx='{x}' cy='{y}' r='30' fill='#ffd77a' opacity='.45' filter='url(#b14)'/><circle cx='{x}' cy='{y}' r='9' fill='#fff2c4'/>" for x,y in((60,150),(270,70),(380,150),(610,140),(700,70),(930,140),(1030,75)))+wc(rot(930,880,-62,.8,pine(300,8))+rot(945,870,-20,.62,pine(260,9))+rot(945,868,0,1.1,berries()))+title('Merry Christmas Eve',None,'#fbe7b2',122,540,1045,0,0)+f"<text x='540' y='1190' text-anchor='middle' font-family='Great Vibes' font-size='120' fill='#fff'>Good Night</text>"+sign('#fff',.7)
C['christmas_morning']=f"<rect width='{W}' height='{H}' fill='#f3e4d6'/>{folds('#fdf6ee','#dfc6b2')}"+paper(540,520,930,560,2.2,'#b3262f',52,.10).replace("#fffdfa","#fffdfa")+text(['May today bring you','peace, joy and the','people you love most'],540,525,2.2,86,108,'#fff8ec')+tape(545,235,-4,'#e2c27a','#fff3d2')+wc(rot(120,330,62,.85,pine(300,2))+rot(120,300,18,.8,pine(290,5))+rot(112,318,0,1.15,berries()))+wc(rot(985,800,-88,.8,pine(300,12))+rot(985,800,-150,.6,pine(260,15))+rot(980,800,0,1.15,berries()))+title('Merry','Christmas','#8f1b24',200,340,1010,555,1212,fs2=205)+sign('#6b3b2c')
FONTS=''.join(f"@font-face{{font-family:'{n}';src:url('file:///home/claude/cards/node_modules/@fontsource/{d}/files/{d}-latin-400-normal.woff2')}}" for n,d in(('Great Vibes','great-vibes'),('Forum','forum')))
if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    Path('out').mkdir(exist_ok=True)
    with sync_playwright() as p:
        import glob
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+glob.glob('/root/.cache/ms-playwright/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=p.chromium.launch(executable_path=ex);pg=b.new_page(viewport=dict(width=W,height=H))
        for k in (sys.argv[1:] or C):
            Path('t.html').write_text(f"<style>{FONTS}body{{margin:0}}</style><svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'>{DEFS}{C[k]}</svg>");pg.goto('file:///home/claude/cards/t.html');pg.evaluate("document.fonts.ready");pg.wait_for_timeout(250)
            print(k,pg.evaluate("[...document.querySelectorAll('text')].map(t=>{const r=t.getBoundingClientRect();return [t.textContent,Math.round(r.left),Math.round(r.right)]}).filter(a=>a[1]<45||a[2]>1035)"));pg.screenshot(path=f'out/{k}.jpg',type='jpeg',quality=94)
        b.close()
