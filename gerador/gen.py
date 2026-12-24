import sys,json,random,math,glob,html
from datetime import date,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from datetime import datetime
from cards import *
from frases import M,A,N,S,E,Q
from fontTools.ttLib import TTFont
from PIL import ImageFont
for n in('forum','great-vibes'):
    if not Path(n+'.ttf').exists():
        f=TTFont(f'node_modules/@fontsource/{n}/files/{n}-latin-400-normal.woff2');f.flavor=None;f.save(n+'.ttf')
_c={}
def tw(t,fs,f='forum'):
    if f not in _c:_c[f]=ImageFont.truetype(f+'.ttf',200)
    return _c[f].getlength(t)*fs/200
def wrap(t,maxw,maxn,fsmax,maxh=9999,fsmin=50):
    """maior letra que cabe, com linhas equilibradas"""
    import itertools
    W_=t.split();n0=len(W_);w1=[tw(' '.join(W_[i:j]),1) for i in range(n0) for j in range(i+1,n0+1)];ix={};q=0
    for i in range(n0):
        for j in range(i+1,n0+1):ix[i,j]=w1[q];q+=1
    for fs in range(fsmax,fsmin-1,-2):
        best=None
        for n in range(2,min(maxn,n0)+1):
            if n*fs*1.24>maxh:continue
            for c in itertools.combinations(range(1,n0),n-1):
                b=(0,)+c+(n0,);w=[ix[b[k],b[k+1]]*fs for k in range(n)];m=max(w)
                if m>maxw or min(w)<.42*m:continue
                cost=sum((m-x)**2 for x in w)/n+(sum(9000 for k in range(1,n) if W_[b[k]-1].lower() in('a','the','to','and','of','your','be','is','for','you','in','may','or','an')))+(sum(-6000 for k in range(1,n) if W_[b[k]-1][-1] in '.,'))+n*2500
                cost+=sum(30000 for k in range(1,n) if W_[b[k]-1][-1]!='.' and b[k]-b[k-1]>=2 and W_[b[k]-2][-1]=='.')
                if best is None or cost<best[0]:best=(cost,[' '.join(W_[b[k]:b[k+1]]) for k in range(n)])
        if best:return best[1],fs
    raise SystemExit('nao coube: '+t)
def tx(L,x,y,a,fs,c,lh=1.24):return "<g class='tx'>"+text([html.escape(l,quote=False) for l in L],x,y,a,fs,fs*lh,c)+"</g>"
def ti(t,x,y,fs,c,anchor='middle'):return f"<text class='ti' x='{x}' y='{y}' font-family='Great Vibes' font-size='{fs}' fill='{c}' text-anchor='{anchor}'>{html.escape(t,quote=False)}</text>"
FL=lambda s:f"<g class='fl' filter='url(#wc)'>{s}</g>"
# ---- flores por cor
COL=dict(rosa=('#f29aa6','#e47e8f','#f7b4bb','#fbd3d6','#fde9ea'),pessego=('#f3a583','#e98b66','#f8c3a6','#fbdac6','#fdeee3'),creme=('#efd9b4','#e2c492','#f6e6c8','#fbf1de','#fffaf0'),vermelho=('#c23b46','#a32833','#d65f66','#e58b8c','#f2b9b6'),lilas=('#b79ae0','#9a79cc','#cdb7ec','#e0d2f4','#f1eafa'),azul=('#8fb4e3','#6d97cf','#b1cdef','#cfe0f6','#eaf2fc'),branco=('#f7f3ec','#e5ddd0','#fffdf8','#ffffff','#ffffff'),amarelo=('#f6c945','#e9ac24','#fadb7c','#fdeaaf','#fff6da'),coral=('#f2806f','#de6353','#f7a294','#fbc6bb','#fde3dd'))
GR=[('#7f9a63','#5f7b48'),('#8ba38a','#6b866c'),('#6f8f7f','#51715f'),('#9aa65e','#7a8743')]
def head(kind,col,r,seed):
    c=COL[col]
    if kind=='rosa':return rose(r,[c[1],c[0],c[2],c[3],c[4]],seed)
    if kind=='girassol':return daisy(r*1.12,17,'#f6b92f','#e89a18','#5b3516','#8a5a2a',seed)
    if kind=='margarida':
        core=('#f2b632','#d9921c') if col!='amarelo' else('#8a5a2a','#5b3516');return daisy(r*1.05,14,c[2] if col!='branco' else '#ffffff',c[0] if col!='branco' else '#efe8dc',*core,seed,2)
def cluster(kind,col,col2,seed,ang,k=1.):
    """ramo de canto; ang = direcao para FORA do papel (graus, 0=cima)"""
    r=R(seed);g=r.choice(GR);s=''
    for d in(-62,-20,24,66):s+=rot(0,0,ang+d+r.uniform(-8,8),1,sprig(5,r.uniform(165,205),*g,seed+int(d),70,23,round_=r.random()<.4,bend=r.uniform(-.15,.15)))
    for d in(130,-130):s+=rot(0,0,ang+d,.8,sprig(4,130,*g,seed+9,58,20))
    o=math.radians(ang-90)
    s+=rot(70*math.cos(o+1.35),70*math.sin(o+1.35),0,1,head(kind,col2,52,seed+2))+rot(74*math.cos(o-1.3),74*math.sin(o-1.3),0,1,head(kind,col2 if kind=='girassol' else col,46,seed+3))+head(kind,col,86,seed+1)
    return rot(0,0,0,k,s)
def stems(kind,col,col2,seed,L=380):
    r=R(seed);c=COL[col];d=COL[col2]
    if kind=='lavanda':return rot(0,0,-20,.9,lavender(L,[*c[:4]],seed,-.06))+rot(6,0,15,.88,lavender(L*.93,[*c[:4]],seed+1,.10))+lavender(L*1.1,[*c[:4]],seed+2,.02)
    if kind=='tulipa':return rot(0,0,-15,.86,tulip(L*.78,*c[:3],bend=-.05))+rot(14,0,19,.82,tulip(L*.68,*d[:3],bend=.10))+tulip(L*1.05,*c[:3],bend=-.02)
    g=r.choice(GR);s=''
    for a,h,q,cc in((-22,.72,58,col2),(20,.66,54,col2),(-2,1.0,76,col)):s+=rot(0,0,a,1,sprig(5,L*h,*g,seed+int(q),60,20)+rot(0,-L*h,-a,1,head(kind,cc,q,seed+int(q))))
    return s
# ---- paletas: fundo, dobra clara, dobra escura, papel, tinta, titulo, fita, pontos, flor1, flor2
PAL={'m':[('#f9d9dd','#fdecee','#eebcc4','#f3e3d6','#2b1d1a','#1d1413','#f4a8b0','#fbdadd','rosa','pessego'),('#fbe3d3','#fff2e8','#f0c5ab','#fffaf3','#3a2118','#4a2316','#f3a583','#fde3d3','pessego','creme'),('#dcebdf','#f1f8f1','#bcd6c2','#fffdf6','#1f3126','#1d3a2a','#9dc3a8','#e4f2e6','branco','rosa'),('#d9e8f6','#f0f7fd','#b7d0e8','#fffdf8','#1d2b3d','#1c3150','#9dbfe3','#e3eefa','azul','branco'),('#fbf0c9','#fffbe8','#eed894','#fffef8','#3a2d0e','#4a370c','#f1cf62','#fdf1c4','amarelo','branco'),('#e9def4','#f8f2fc','#cfbbe6','#fffcff','#2c2140','#3b2560','#bfa3e2','#ecdff8','lilas','branco'),('#f7efe4','#fffaf2','#e2d0b8','#ffffff','#33291e','#4b3621','#d9bb91','#f5e7d2','creme','pessego'),('#fbd9d2','#ffeee9','#f0b3a7','#fff8f4','#3b1a16','#7a2620','#f29a8b','#fddcd5','coral','creme'),('#e3ead6','#f5f8ec','#c3d0aa','#fffef8','#28301b','#38451f','#b2c388','#eaf1d8','branco','amarelo'),('#d6ecec','#effafa','#aed3d3','#fffdf9','#163133','#12474a','#8cc6c5','#def2f1','rosa','branco')],
't':[('#f7e7c4','#fdf5df','#e9cf97','#fffaf0','#33240f','#3a2408','#e9b44c','#fbe6b8','amarelo','creme'),('#f3d2bd','#fce9dc','#e0a98b','#fff7f0','#3a1c10','#6b2c14','#dd8c66','#fae0d1','pessego','amarelo'),('#cfe6f5','#eaf6fd','#a5cce6','#fffdf6','#16293a','#123a5c','#86b9de','#dceefa','branco','amarelo'),('#e2e6c8','#f5f7e6','#c3ca97','#fffef6','#2c3014','#3f4718','#b3bd6d','#eef1d5','branco','pessego'),('#fadccb','#fff1e8','#f0b89b','#fffaf5','#3d2014','#7b3318','#ef9f79','#fde2d4','coral','creme'),('#efe2cf','#fbf5ea','#d8bf9c','#fffdf8','#33261a','#5a3b1c','#cba06a','#f3e4cd','creme','branco'),('#cbe5dd','#e9f6f2','#9fccbf','#fffdf8','#12302a','#0f4a3d','#7cbfac','#d9f0e9','amarelo','branco'),('#f5d3d8','#fdeaed','#e4a9b3','#fffaf8','#3c1a22','#7a2238','#df8c9c','#fadde2','rosa','creme')],
'n':[('#1b2350','#3a3a7c','#6d5a9e','#ece6f3','#251d42','#fff6df','#b7a3dd','#e6dcf6','lilas','branco'),('#10233f','#1d4068','#4a7aa0','#eaf1f7','#142a42','#fdf3d5','#93b8d8','#dce9f4','azul','branco'),('#2c1a3f','#53305f','#9a5f80','#f6e9ef','#3a1a33','#ffeede','#d79bb5','#f7dfe8','rosa','creme'),('#0f2b2f','#1d4c50','#4d8583','#eaf3ef','#12322f','#fdf2d2','#8fc0b5','#dcefe9','branco','amarelo'),('#201d3d','#3f3767','#8a6d9b','#fdf3e4','#2c2148','#ffe9c4','#e2b87c','#fbeacd','creme','pessego'),('#181d38','#33365f','#c07f78','#fff1e8','#33203a','#ffe7d2','#eba58c','#fcdccd','pessego','coral'),('#152417','#2c4a30','#6d8c5e','#f3f2e2','#1f2f1d','#faf0cc','#a9bd84','#e8efd6','branco','lilas')]}
TEMA=dict(natal=('#7d1f28','#a83641','#5b131b','#fdf6ea','#3a1517','#ffeccb','#d9b665','#fff3d2'),ano=('#141a38','#2d3566','#9a7a3c','#fdf6e6','#22213f','#fbe3a5','#d8b25a','#fff3d2'),amor=('#f7c6cc','#fde3e6','#e58d9b','#fffaf8','#5a1524','#a11c36','#e2687c','#fbd3d9'),verde=('#d5e8cf','#eef7ea','#9cc48f','#fffef6','#173318','#1f5a2a','#74ab6a','#dcefd6'))
def bg(p,per,seed,dark):
    if not dark:
        r=R(seed);s=f"<rect width='{W}' height='{H}' fill='{p[0]}'/>";f=folds(p[1],p[2])
        if r.random()<.5:f=f"<g transform='translate({W},0) scale(-1,1)'>{f}</g>"
        return s+f+(shadowleaf(r.choice((-40,1120)),r.uniform(900,1100),r.uniform(-45,45),1.3,.13,p[5]) if r.random()<.5 else '')
    return f"<defs><linearGradient id='nt' x2='0' y2='1'><stop offset='0' stop-color='{p[0]}'/><stop offset='.6' stop-color='{p[1]}'/><stop offset='1' stop-color='{p[2]}'/></linearGradient></defs><rect width='{W}' height='{H}' fill='url(#nt)'/>"
def sky_(seed,mx,my):
    r=R(seed);s=stars(seed,130,'#fff',1250)+''.join(rot(r.uniform(60,1020),r.uniform(40,230),0,1,star(r.uniform(12,24))) for _ in range(6));return s+rot(mx,my,-18,1,moon(78))
def fire(seed):
    r=R(seed);s=''
    for x,y,q in((170,170,120),(900,150,140),(560,95,85)):
        c=r.choice(('#ffd977','#ffb3a0','#cfe0ff'));s+=''.join(rot(x,y,i*15,1,f"<path d='M0 {-q*.3} V{-q}' stroke='{c}' stroke-width='3.5' stroke-linecap='round' opacity='.85'/><circle cy='{-q*1.08}' r='4.5' fill='#fff3cf'/>") for i in range(24))
    return s
def heart(k,c):return f"<path transform='scale({k})' d='M0 30 C-60 -10 -34 -56 0 -26 C34 -56 60 -10 0 30Z' fill='{c}'/>"
def trevo(k):return rot(0,0,8,k,''.join(rot(0,0,a,1,"<path d='M0 0 C-60 -34 -40 -92 0 -62 C40 -92 60 -34 0 0Z' fill='#4f9a4b'/><path d='M0 -4 V-52' stroke='#fff' stroke-opacity='.4' stroke-width='3'/>") for a in(-100,0,100))+"<path d='M0 0 Q10 46 34 74' stroke='#3c7d3b' stroke-width='9' fill='none' stroke-linecap='round'/>")
def deco(tema,kind,c1,c2,seed,ang,k):
    if tema=='natal':
        return rot(0,0,0,k*.9,''.join(rot(0,0,ang+d,.75,pine(270,seed+int(d)+90)) for d in(-70,-15,45))+berries(1.35))
    if tema=='verde':return rot(0,0,0,k,rot(-30,-10,-10,1,trevo(1.15))+rot(70,60,25,1,trevo(.7))+rot(-80,75,-25,1,trevo(.6)))
    if tema=='ano':return rot(0,0,0,k,''.join(rot(x,y,0,1,star(q,'#e9c46a')) for x,y,q in((0,0,72),(80,-46,34),(-74,52,38),(62,74,24),(-62,-66,22))))
    return cluster(kind,c1,c2,seed,ang,k)
def card(i,per,frase,t1,t2,tema=None):
    seed=i*3+'mtn'.index(per)+100;r=R(seed*7+1);dark=per=='n' and tema!='amor' or tema in('ano','natal')
    p=list(PAL[per][(i*3+i//len(PAL[per]))%len(PAL[per])])
    if tema in TEMA:p[:8]=TEMA[tema]
    if tema=='amor':p[8:]=['vermelho','rosa']
    c1,c2=p[8],p[9]
    if tema=='ano' and per!='m' :pass
    lay='ABCDE'[(i+'mtn'.index(per)*2)%5]
    if tema and lay in'CD':lay='AB'[i%2]
    kind=r.choice({'m':['rosa','margarida','rosa'],'t':['girassol','margarida','rosa'],'n':['rosa','margarida','rosa']}[per])
    if kind=='girassol' and i%len(PAL['t']) in(7,):kind='rosa'
    ink,tc=p[4],p[5];s=bg(p,per,seed,dark);full=f'{t1} {t2}'
    def night(mx,my):
        if tema=='ano':return f"<g opacity='{.38 if lay=='B' else .9}'>"+fire(seed)+'</g>'+stars(seed,90,'#fff')
        if tema=='natal':return snow(seed,60)
        return sky_(seed,mx,my) if dark else ''
    flip=r.random()<.5
    if lay=='A':       # papel rasgado em cima, titulo em 2 linhas embaixo
        a=r.uniform(-3.2,3.2);L,fs=wrap(frase,760,4,92,400);s+=night(870 if flip else 210,120)
        s+=paper(540,515,930,560,a,p[3],seed)+tape(540+r.uniform(-70,70),240,r.uniform(-7,7),p[6],p[7])
        x=130 if flip else 950;s+=FL(rot(x,262,0,1,deco(tema,kind,c1,c2,seed,-45 if flip else 45,.78)))+FL(rot(1080-x+(0 if flip else 0),808,0,1,deco(tema,kind,c1,c2,seed+4,135 if flip else -135,.72)))
        f=min(200,900/tw(t2,1,'great-vibes'));xo=0 if flip else 0
        s+=tx(L,540,532,a,fs,ink)
        if flip:s+=ti(t1,330,1022,min(200,f*1.1),tc)+ti(t2,min(560,1010-tw(t2,f*.92,'great-vibes')/2),1222,f*.92,tc)
        else:s+=ti(t1,640,1022,min(200,f*1.1),tc)+ti(t2,540,1222,f*.92,tc)
    elif lay=='B':     # titulo em cima, papel grande embaixo
        a=r.uniform(-2.6,2.6);f=min(178,880/tw(full,1,'great-vibes'));L,fs=wrap(frase,770,5,104,500);s+=night(930,96)
        s+=paper(540,800,930,720,a,p[3],seed)+tape(540+r.uniform(-60,60),446,r.uniform(-6,6),p[6],p[7])
        x=135 if flip else 945;s+=FL(rot(x,505,0,1,deco(tema,kind,c1,c2,seed,-45 if flip else 45,.76)))+FL(rot(1080-x,1128,0,1,deco(tema,kind,c1,c2,seed+4,135 if flip else -135,.86)))
        s+=tx(L,540,800,a,fs,ink)+ti(full,540,275,f,tc)
    elif lay=='C':     # arco com buques nos pes
        k2=r.choice({'m':['tulipa','lavanda','rosa','tulipa'],'t':['girassol','tulipa','margarida'],'n':['lavanda','rosa','margarida']}[per]);col=(('lilas','lilas') if k2=='lavanda' else (c1,c2))
        L,fs=wrap(frase,640,5,80,400);s+=night(955,110)
        s+=f"<path d='M130 1400 V560 A410 410 0 0 1 950 560 V1400Z' fill='{p[3]}' filter='url(#sh)'/><path d='M158 1400 V560 A382 382 0 0 1 922 560 V1400' fill='none' stroke='{p[6]}' stroke-width='4' opacity='.8'/>"
        s+=FL(rot(165,1330,-4,1,stems(k2,*col,seed,330))+rot(915,1330,4,1,stems(k2,*col,seed+5,300)))
        f=min(165,600/tw(t2,1,'great-vibes'));tc2=ink if dark else tc
        s+=ti(t1,540,430,min(165,f),tc2)+ti(t2,540,430+f*1.03,f,tc2)+tx(L,540,430+f*1.03+f*.50+max(200,len(L)*fs*.62),0,fs,ink)
    elif lay=='D':     # guirlanda redonda
        L,fs=wrap(frase,570,5,70,330);s+=night(940,100)
        s+=f"<circle cx='540' cy='660' r='452' fill='{p[3]}' filter='url(#sh)'/>";q='';g=r.choice(GR);rad=455
        for j in range(26):
            b=j*360/26;x=540+rad*math.sin(math.radians(b));y=660-rad*math.cos(math.radians(b));q+=rot(x,y,b+90+r.uniform(-28,28),1,sprig(4,118,*g,seed+j,54,18))
        for b,k,h in((205,.92,c1),(228,.62,c2),(182,.60,c2),(248,.42,c1),(25,.74,c1),(46,.50,c2),(6,.48,c2)):
            x=540+rad*math.sin(math.radians(b));y=660-rad*math.cos(math.radians(b));q+=rot(x,y,0,1,head(kind,h,92*k,seed+b))
        s+=FL(q);f=min(148,640/tw(full,1,'great-vibes'));tc2=ink if dark else tc
        s+=ti(full,540,500,f,tc2)+f"<path d='M440 545 H520 M560 545 H640' stroke='{p[6]}' stroke-width='3'/>"+rot(540,545,0,.32,heart(1,p[6]))+tx(L,540,755,0,fs,ink)
    else:              # E: papel inteiro inclinado, titulo dentro, ramo no topo
        a=r.uniform(-2,2);L,fs=wrap(frase,730,5,88,430);s+=night(110,100)
        s+=paper(540,690,900,1060,a,p[3],seed);f=min(190,760/tw(t2,1,'great-vibes'));tc2=ink if dark else tc
        s+=FL(rot(540,178,0,1,deco(tema,kind,c1,c2,seed,0,.92)))+FL(rot(125 if flip else 955,1185,0,1,deco(tema,kind,c2 if kind!='girassol' else c1,c1,seed+4,-135 if flip else 135,.74)))
        s+=rot(540,690,a,1,rot(-540,-690,0,1,ti(t1,540,475,min(190,f),tc2)+ti(t2,540,475+f*.98,f,tc2)))+tx(L,540,475+f*.98+f*.48+max(215,len(L)*fs*.62),a,fs,ink)
    return s+sign('#ffffff' if dark and lay not in'C' else p[4],.6)
ET=ZoneInfo('America/New_York');HOR=dict(m=(7,30),t=(13,0),n=(21,0));TT=dict(m=('Good','Morning'),t=('Good','Afternoon'),n=('Good','Night'));GG=dict(m='Good morning!',t='Good afternoon!',n='Good night!')
def plano():
    ix=dict(m=0,t=0,n=0);out=[]
    for i in range(90):
        d=date(2026,12,25)+timedelta(i)
        for k,per in enumerate('mtn'):
            if i==0 and per=='m':continue
            sp=S.get((d.month,d.day,per))
            if sp:t1,t2,fr,leg,tema=sp
            else:
                fr=dict(m=M,t=A,n=N)[per][ix[per]];ix[per]+=1;t1,t2=TT[per];tema=None;leg=f"{GG[per]} {E[per][(i+k)%6]} {Q[per][(i+dict(m=0,t=5,n=8)[per])%17]}"
            w=datetime(d.year,d.month,d.day,*HOR[per],tzinfo=ET)
            out.append(dict(id=f"{d}_{ {'m':'1_morning','t':'2_afternoon','n':'3_night'}[per]}".replace(' ',''),i=i,per=per,frase=fr,t1=t1,t2=t2,tema=tema,legenda=leg,dueAt=w.isoformat()))
    return out
JS="""()=>{const T=[...document.querySelectorAll('.tx text,.ti')].map(t=>t.getBoundingClientRect());const P=[...document.querySelectorAll('.fl path,.fl circle,.fl ellipse')].map(t=>t.getBoundingClientRect()).filter(r=>r.width<260&&r.height<260);let n=0;for(const t of T){const y0=t.top+t.height*.22,y1=t.bottom-t.height*.2;for(const p of P)if(p.right>t.left+6&&p.left<t.right-6&&p.bottom>y0&&p.top<y1)n++}
let tt=0;for(let a=0;a<T.length;a++)for(let b=a+1;b<T.length;b++){const p=T[a],q=T[b];const oy=Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top);if(oy>Math.min(p.height,q.height)*.42&&Math.min(p.right,q.right)>Math.max(p.left,q.left))tt++}
return [n,tt,Math.min(...T.map(r=>r.left)),Math.max(...T.map(r=>r.right))]}"""
if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    P=plano();sel=sys.argv[1:];Path('banco').mkdir(exist_ok=True);bad=[]
    if sel:P=[P[int(x)] for x in sel]
    with sync_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0];b=p.chromium.launch(executable_path=ex);pg=b.new_page(viewport=dict(width=W,height=H))
        Path('g.html').write_text(f"<style>{FONTS}body{{margin:0}}</style><span style='font-family:Forum'>a</span><span style='font-family:Great Vibes'>a</span>");pg.goto('file:///home/claude/cards/g.html');pg.evaluate("document.fonts.ready")
        for c in P:
            sv=f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'>{DEFS}{card(c['i'],c['per'],c['frase'],c['t1'],c['t2'],c['tema'])}</svg>"
            pg.evaluate("s=>{document.body.innerHTML=s}",sv);pg.evaluate("document.fonts.ready");q=pg.evaluate(JS)
            if q[0]>6 or q[1] or q[2]<36 or q[3]>1044:bad.append((c['id'],[round(x) for x in q]))
            pg.screenshot(path=f"banco/{c['id']}.jpg",type='jpeg',quality=86)
        b.close()
    print(len(P),'feitas; revisar',len(bad),bad[:60])
