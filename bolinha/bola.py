"""Videos de bolinha da Mandy. uso: python3 bola.py MODO SEMENTE saida.mp4 [quadro.png t]   modos: copos martelo laminas prensa anel cresce"""
import sys,math,random,ctypes,subprocess,colorsys,json,os
import numpy as np,cairocffi as cr
W,H,FPS=1080,1920,30;CX,CY,RI=540,985,448
HERE=os.path.dirname(os.path.abspath(__file__));P=ctypes.CDLL(HERE+'/phys.so');f_=ctypes.c_float;fp=ctypes.POINTER(f_);ip=ctypes.POINTER(ctypes.c_int)
P.init.argtypes=[f_]*5+[ctypes.c_int];P.add.argtypes=[f_]*5+[ctypes.c_int];P.kick.argtypes=[f_];P.step.argtypes=[ctypes.c_int]*2+[ip,fp,fp,ip,f_,ctypes.c_int,ctypes.c_int,fp,ctypes.c_int]
P.blit.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,f_,f_,f_]
hx=lambda s:tuple(int(s[i:i+2],16)/255 for i in(1,3,5))
TEMAS=[dict(n='noite',bg=('#12141d','#07080d'),a='#8d90b8',b='#3a3b5e',pal=['#ff6f86','#ffd166','#7fe08a','#6fd3ff','#b79bff'],cor='#19c2a0',cbg=('#0d3336','#010c10')),
dict(n='roxo',bg=('#241540','#0a0614'),a='#a58ce0',b='#4a2f86',pal=['#ff8a3d','#ffd84d','#5ef0c0','#7fb4ff','#ff7ad1'],cor='#ff7a2a',cbg=('#3a1c6e','#0c0520')),
dict(n='azul',bg=('#0f2444','#050b18'),a='#7fa8dc',b='#274b80',pal=['#ff5d73','#ffc145','#4be3a4','#4cc3ff','#f08bff'],cor='#ff4f6d',cbg=('#143c78','#040c1f')),
dict(n='vinho',bg=('#3a1220','#10050a'),a='#d98aa0',b='#7a2b45',pal=['#ffd166','#ff9e64','#7be0c3','#86b6ff','#ffb3d1'],cor='#ffc233',cbg=('#6b1a34','#160409')),
dict(n='mata',bg=('#10301f','#040d08'),a='#86c79a',b='#2d6342',pal=['#ffe066','#ff8066','#66e0ff','#c39bff','#a6f06f'],cor='#3f8dff',cbg=('#17563a','#04120b')),
dict(n='grafite',bg=('#23252b','#0a0b0d'),a='#c3c8d2',b='#585e6b',pal=['#ff3f5e','#ffb020','#22d3a5','#3aa0ff','#a86bff'],cor='#b05cff',cbg=('#343842','#0b0c10'))]
SC=[0,2,4,7,9]
def nota(i,base=196):return base*2**((SC[i%5]+12*(i//5))/12)
class Som:
    def __init__(s,T):s.a=np.zeros(int((T+1)*44100),np.float32);s.last=-1
    def tom(s,t,f,v=.3,d=.16,harm=.35,gap=.035):
        if t-s.last<gap:return
        s.last=t;n=int(44100*d*5);x=np.arange(n)/44100;w=(np.sin(6.2832*f*x)+harm*np.sin(6.2832*f*2*x)*np.exp(-x/d*1.6)+.12*np.sin(6.2832*f*3.98*x)*np.exp(-x/d*5))*np.exp(-x/d)*np.minimum(1,x/.003);s.p(t,w*v)
    def p(s,t,w):
        i=int(t*44100)
        if i<0 or i>=len(s.a):return
        e=min(len(s.a),i+len(w));s.a[i:e]+=w[:e-i].astype(np.float32)
    def bum(s,t,f=58,v=.55,d=.13):
        x=np.arange(int(44100*d*5))/44100;s.p(t,np.sin(6.2832*(f*x+f*.02*(1-np.exp(-x/.02))))*np.exp(-x/d)*np.minimum(1,x/.004)*v)
    def sopro(s,t,d=.3,v=.12,f0=.06,f1=.2):
        n=int(44100*d);z=np.random.default_rng(int(t*1000)).normal(size=n);k=np.linspace(f0,f1,n);y=np.zeros(n);q=0.
        c=np.cumsum(z);m=24;y=(z-np.convolve(z,np.ones(m)/m,'same'))*.5+np.convolve(z,np.ones(m)/m,'same')*2;s.p(t,y*np.sin(np.pi*np.linspace(0,1,n))**2*v)
    def fim(s,t,bom=True):
        for i,k in enumerate((0,2,4,5,7) if bom else (7,5,4,2,0)):s.last=-1;s.tom(t+i*.09,nota(k,262),.32,.4)
        s.sopro(t,.9,.22);s.bum(t,46,.7,.3)
    def salva(s,p):
        a=np.tanh(s.a*1.15)*.86;import wave;w=wave.open(p,'wb');w.setparams((1,2,44100,0,'NONE',''));w.writeframes((a*32767).astype('<i2').tobytes());w.close()
class Tela:
    def __init__(s,out,T,som,parar=None):
        s.sf=cr.ImageSurface(cr.FORMAT_ARGB32,W,H);s.c=cr.Context(s.sf);s.bg=cr.ImageSurface(cr.FORMAT_ARGB32,W,H);s.out=out;s.som=som;s.n=0;s.parar=parar
        s.bu=np.frombuffer(s.sf.get_data(),np.uint8);s.gu=np.frombuffer(s.bg.get_data(),np.uint8);s.ptr=s.bu.ctypes.data
        s.ff=None if parar else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out+'.v.mp4'],stdin=subprocess.PIPE)
    def ini(s):s.sf.flush();s.bu[:]=s.gu;s.sf.mark_dirty();return s.c
    def fimq(s):
        s.sf.flush()
        if s.parar:
            if s.n in s.parar:s.sf.write_to_png(f'{s.out}_{s.n:04d}.png')
        else:s.ff.stdin.write(s.bu.tobytes())
        s.n+=1
    def fecha(s):
        if s.parar:return
        s.ff.stdin.close();s.ff.wait();s.som.salva(s.out+'.wav');subprocess.run(['ffmpeg','-v','error','-y','-i',s.out+'.v.mp4','-i',s.out+'.wav','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',s.out],check=True);os.remove(s.out+'.v.mp4');os.remove(s.out+'.wav')
def txt(c,t,x,y,fs,col,bold=True,al=1,font='DejaVu Sans'):
    c.select_font_face(font,cr.FONT_SLANT_NORMAL,cr.FONT_WEIGHT_BOLD if bold else cr.FONT_WEIGHT_NORMAL);c.set_font_size(fs);e=c.text_extents(t);c.move_to(x-e[2]/2-e[0],y);c.set_source_rgba(*col,al);c.show_text(t);c.new_path()
def fundo(b,c1,c2,cy=.5,r=1150):
    c=cr.Context(b);g=cr.RadialGradient(540,H*cy,60,540,H*cy,r);g.add_color_stop_rgb(0,*hx(c1));g.add_color_stop_rgb(1,*hx(c2));c.set_source(g);c.paint();txt(c,'M a n d y',540,1838,24,(1,1,1),False,.30);return c
def tit(c,t,s,col=(1,1,1)):
    fs=62
    while True:
        c.select_font_face('DejaVu Sans',cr.FONT_SLANT_NORMAL,cr.FONT_WEIGHT_BOLD);c.set_font_size(fs)
        if c.text_extents(t)[2]<960:break
        fs-=2
    txt(c,t,540,352,fs,col);txt(c,s,540,412,31,(.62,.62,.72),False)
def sprites(cols,r,S):
    out=np.zeros((len(cols),16,S,S,4),np.uint8)
    for k,co in enumerate(cols):
        for q in range(16):
            sf=cr.ImageSurface(cr.FORMAT_ARGB32,S,S);c=cr.Context(sf);x=S/2+(q%4)/4;y=S/2+(q//4)/4;g=cr.RadialGradient(x-r*.35,y-r*.4,r*.1,x,y,r*1.05);a=hx(co);g.add_color_stop_rgb(0,*[min(1,v*.45+.6) for v in a]);g.add_color_stop_rgb(.38,*a);g.add_color_stop_rgb(1,*[v*.55 for v in a]);c.arc(x,y,r,0,7);c.set_source(g);c.fill();sf.flush();out[k,q]=np.frombuffer(sf.get_data(),np.uint8).reshape(S,-1,4)[:,:S]
    return np.ascontiguousarray(out)
def poly(c,pts,fill,line=None,lw=3):
    c.move_to(*pts[0]);[c.line_to(*p) for p in pts[1:]];c.close_path()
    if isinstance(fill,tuple):c.set_source_rgb(*fill)
    else:c.set_source(fill)
    if line:c.fill_preserve();c.set_source_rgb(*line);c.set_line_width(lw);c.stroke()
    else:c.fill()
ease=lambda u:u*u*(3-2*u)
def ordem(p):
    a=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)));return p if a>0 else p[::-1]
# ============ simulacao de multidao
def multidao(modo,seed,out,parar=None):
    r=random.Random(seed*31+7);tm=TEMAS[(seed//6+seed)%len(TEMAS)];T=r.uniform(33,42);E=4.6;som=Som(T+E);t_=Tela(out,T+E,som,parar);rad=r.choice([10.5,11.5,12.5]);A,Bc=hx(tm['a']),hx(tm['b'])
    c=fundo(t_.bg,*tm['bg']);TT={'martelo':[('Will It Overflow?','every hit splits a ball'),('Can The Hammer Keep Up?','every hit makes one more'),('How Many Before It Breaks?','every hit splits a ball')],'laminas':[('Guess The Final Count!','every hit makes 2 more'),('Will The Blades Survive?','every hit makes 2 more'),('Watch Until It Breaks!','every touch makes 2 more')],'prensa':[('Can The Press Handle It?','every crushed ball makes 3 more'),('Too Many For The Press?','every crush makes 3 more')]}[modo];tt=TT[(seed//6)%len(TT)]
    kids=dict(martelo=1,laminas=2,prensa=3)[modo];P.init(CX,CY,RI,r.choice([1300,1500,1750]) if modo!='laminas' else r.choice([500,700,900]),r.choice([.5,.6,.7]) if modo!='laminas' else .85,seed);st=[]
    n0=dict(martelo=1,laminas=4,prensa=4)[modo]
    for i in range(n0):P.add(CX+r.uniform(-90,90),CY-r.uniform(60,220),r.uniform(-250,250),0,rad,i)
    pal=tm['pal'];S=int(rad*2+6);sp=sprites(pal,rad,S)
    L=RI*2*.86;fr=r.uniform(.30,.36);amp=r.uniform(.40,.47);nb=r.choice([5,6,7]);bl=RI*r.uniform(.78,.86);bw=RI*.085;sp_=r.uniform(.30,.38) if modo=='laminas' else r.uniform(.22,.28);tilt=math.radians(r.choice([-3,3]))
    piv=(CX,CY-RI-2)
    if modo=='martelo':
        fl=CY+RI*r.uniform(.55,.62)-piv[1]
        for i in range(16):   # piso em arco
            a0=math.radians(-46+92*i/16);a1=math.radians(-46+92*(i+1)/16);st.append(ordem([(piv[0]+fl*math.sin(a0),piv[1]+fl*math.cos(a0)),(piv[0]+fl*math.sin(a1),piv[1]+fl*math.cos(a1)),(piv[0]+fl*math.sin(a1)*1.05,CY+RI+80),(piv[0]+fl*math.sin(a0)*1.05,CY+RI+80)]))
        for sd in(-1,1):st.append(ordem([(CX+sd*RI*.56,CY-RI*.12),(CX+sd*RI*1.2,CY-RI*.62),(CX+sd*RI*1.2,CY+RI*.75),(CX+sd*RI*.80,CY+RI*.60)]))
        NM=700
    elif modo=='laminas':NM=int(.70*RI*RI/rad/rad)
    else:
        fy=CY+RI*.60;st.append(ordem([(CX-RI*1.2,fy-math.tan(tilt)*RI*1.2),(CX+RI*1.2,fy+math.tan(tilt)*RI*1.2),(CX+RI*1.2,CY+RI*1.4),(CX-RI*1.2,CY+RI*1.4)]));NM=int(.62*RI*RI/rad/rad)
    if modo=='martelo':NM=int(NM*(11.5/rad)**2)
    def moveis(t):
        if modo=='martelo':
            a=amp*math.sin(6.2832*fr*t+1.1);R_=lambda x,y:(piv[0]+x*math.cos(a)-y*math.sin(a),piv[1]+x*math.sin(a)+y*math.cos(a));hw=RI*.125
            return [ordem([R_(-hw,fl-RI*.52),R_(hw,fl-RI*.52),R_(hw,fl-4),R_(-hw,fl-4)]),ordem([R_(-9,0),R_(9,0),R_(9,fl-RI*.52),R_(-9,fl-RI*.52)])]
        if modo=='laminas':
            o=[];g=math.radians(18)+math.radians(28)*math.sin(6.2832*sp_*t-1.2)
            for k in range(nb):
                b=6.2832*k/nb+.3;px,py=CX+(RI-4)*math.cos(b),CY+(RI-4)*math.sin(b);d=b+math.pi+(math.pi/2-.15)*0+g+math.radians(14);ux,uy=math.cos(d),math.sin(d);q=[]
                for i in range(6):u=i/5;h=bw*math.sin(math.pi*u)**.8*.5;q.append((px+ux*bl*u-uy*h,py+uy*bl*u+ux*h))
                for i in range(4,0,-1):u=i/5;h=bw*math.sin(math.pi*u)**.8*.5;q.append((px+ux*bl*u+uy*h,py+uy*bl*u-ux*h))
                o.append(ordem(q))
            return o
        u=(t*sp_*1.25+.72)%1;h=1-(u/.42)**2 if u<.42 else (0 if u<.5 else ease((u-.5)/.5));gap=rad*1.35+min(230,max(0,P.count()-30)*.17)
        y=fy-gap-(RI*1.18-gap)*h;tk=RI*.13;w=RI*.72;q=math.tan(tilt)*w;return [ordem([(CX-w,y-tk-q),(CX+w,y-tk+q),(CX+w,y+q),(CX-w,y-q)])]
    alv=lambda t:max(n0,NM*math.exp(-(1-min(1,t/T))**1.0*math.log(NM/n0)*1.0)*1.04)
    frag=[];an=[];sh=0;TF=int((T+E)*FPS);ant=moveis(0);fly=False;fimt=None
    ns=r.choice([40,48,56]);base=r.choice([165,196,220])
    for f in range(TF):
        t=f/FPS;mv=moveis(t);PG=mv+st;nv=(ctypes.c_int*len(PG))(*[len(p) for p in PG]);vv=np.array([q for p in PG for q in p],np.float32).ravel();vl=np.zeros_like(vv)
        k=0
        for p,a in zip(mv,ant):
            for (x,y),(x0,y0) in zip(p,a):vl[k]=(x-x0)*30;vl[k+1]=(y-y0)*30;k+=2
        ant=mv;fg=(ctypes.c_int*len(PG))(*([1]+[0]*(len(PG)-1) if modo!='laminas' else [1]*len(PG)));ev=np.zeros(4*400,np.float32)
        n=P.step(8,len(PG),nv,vv.ctypes.data_as(fp),vl.ctypes.data_as(fp),fg,90. if modo!='martelo' else 130.,0 if fly else int(alv(t)),kids,ev.ctypes.data_as(fp),400)
        for i in range(min(n,14)):
            som.tom(t+i*.004,nota(int(r.random()*7)+(3 if P.count()>300 else 0),base),.20 if P.count()>200 else .30,.10)
        for i in range(min(n,26)):an.append((ev[i*4+1],ev[i*4+2],int(ev[i*4+3]),f))
        if modo=='martelo' and f%round(FPS/fr/2)==0:som.bum(t,70,.35)
        if modo=='prensa' and abs((t*sp_*1.25+.72)%1-.42)<sp_*1.25/60:som.bum(t,62,.6);sh=8
        if not fly and t>=T:
            fly=True;P.setopen(1);P.kick(430.);som.fim(t,False);sh=26
            for i in range(ns):
                b=6.2832*i/ns;s_=r.uniform(260,720);frag.append([CX+(RI+16)*math.cos(b),CY+(RI+16)*math.sin(b),math.cos(b)*s_+r.uniform(-80,80),math.sin(b)*s_-r.uniform(100,420),b,r.uniform(-6,6)])
        c=t_.ini();z=1+(.13*ease(min(1,(t-T)/2.5)) if fly else 0);dx=r.uniform(-1,1)*sh*.6;dy=r.uniform(-1,1)*sh*.6;sh*=.86
        c.save();c.translate(CX+dx,CY+dy);c.scale(z,z);c.translate(-CX,-CY)
        c.arc(CX,CY,RI,0,7);c.set_source_rgba(0,0,0,.28);c.fill()
        c.save();c.arc(CX,CY,RI+1,0,7);c.clip()
        if modo=='martelo':
            c.set_source_rgb(*[v*.72 for v in A]);c.move_to(CX-RI*1.2,CY+RI*1.3);[c.line_to(piv[0]+fl*math.sin(math.radians(q)),piv[1]+fl*math.cos(math.radians(q))) for q in range(-46,47,2)];c.line_to(CX+RI*1.2,CY+RI*1.3);c.close_path();c.fill()
            for p in st[-2:]:poly(c,p,tuple(v*.72 for v in A),A,3)
        if modo=='prensa':g=cr.LinearGradient(0,fy,0,CY+RI);g.add_color_stop_rgb(0,.30,.31,.35);g.add_color_stop_rgb(1,.08,.08,.10);poly(c,st[0],g)
        c.restore()
        for sd in(-1,1):
            if modo=='prensa':c.rectangle(CX+sd*RI*.76-5,CY-RI*.72,10,RI*1.36);c.set_source_rgb(.30,.31,.36);c.fill()
        if modo=='martelo':
            poly(c,mv[1],tuple(min(1,v*1.05) for v in A));poly(c,mv[0],tuple(min(1,v*1.02) for v in A),(1,1,1),3);q=mv[0];mx=[sum(p[0] for p in q)/4,sum(p[1] for p in q)/4]
            a=amp*math.sin(6.2832*fr*t+1.1);c.save();c.translate(*mx);c.rotate(a);c.set_line_width(5);c.set_line_cap(cr.LINE_CAP_ROUND)
            for i in range(5):c.move_to(-RI*.07,-RI*.12+i*RI*.07);c.line_to(RI*.07,-RI*.12+i*RI*.07)
            c.set_source_rgba(0,0,0,.28);c.stroke();c.restore();c.arc(piv[0],piv[1]+8,20,0,7);c.set_source_rgb(*A);c.fill();c.arc(piv[0],piv[1]+8,9,0,7);c.set_source_rgb(.05,.05,.1);c.fill()
        elif modo=='laminas':
            for p in mv:
                x0,y0=p[0];x1,y1=p[5];nx,ny=(y1-y0)/bl,-(x1-x0)/bl;mx_,my_=(x0+x1)/2,(y0+y1)/2;g=cr.LinearGradient(mx_-nx*bw*.5,my_-ny*bw*.5,mx_+nx*bw*.5,my_+ny*bw*.5);g.add_color_stop_rgb(0,.45,.46,.50);g.add_color_stop_rgb(.55,.97,.97,1);g.add_color_stop_rgb(1,.62,.63,.68);poly(c,p,g)
        else:
            q=sorted(mv[0],key=lambda p:p[1]);x0,x1=CX-RI*.72,CX+RI*.72;yl=min(p[1] for p in mv[0] if p[0]<CX);yr=min(p[1] for p in mv[0] if p[0]>CX);tk=RI*.13
            c.move_to(x0,yl);c.curve_to(CX-RI*.4,yl-RI*.27,CX+RI*.4,yr-RI*.27,x1,yr);c.close_path();g=cr.LinearGradient(0,yl-RI*.25,0,yl);g.add_color_stop_rgb(0,.30,.31,.36);g.add_color_stop_rgb(1,.12,.12,.15);c.set_source(g);c.fill();c.set_line_width(5);c.move_to(CX,CY-RI);c.line_to(CX,(yl+yr)/2-RI*.18);c.set_source_rgb(.80,.68,.36);c.stroke()
            g=cr.LinearGradient(0,yl,0,yl+tk);g.add_color_stop_rgb(0,.98,.98,1);g.add_color_stop_rgb(1,.60,.61,.66);poly(c,mv[0],g);c.set_dash([14,10]);c.set_line_width(9);c.move_to(x0,yl+3);c.line_to(x1,yr+3);c.set_source_rgb(*hx('#f3c22b'));c.stroke();c.set_dash([])
        c.restore();t_.sf.flush();P.blit(t_.ptr,W,H,sp.ctypes.data,S,len(pal),CX-dx/max(z-1,1e9),CY,z);t_.sf.mark_dirty()
        c.save();c.translate(CX+dx,CY+dy);c.scale(z,z);c.translate(-CX,-CY);an=[q for q in an if f-q[3]<11]
        for x,y,k,f0 in an:
            u=(f-f0)/11;c.new_sub_path();c.arc(x,y,rad*(1+2.4*u),0,7);c.set_line_width(3*(1-u)+.5);c.set_source_rgba(*hx(pal[k%len(pal)]),.75*(1-u));c.stroke()
        if not fly:
            c.set_line_width(28);c.arc(CX,CY,RI+15,0,7);c.set_source_rgb(*Bc);c.stroke();c.set_line_width(2);c.set_source_rgba(0,0,0,.25)
            for i in range(ns):b=6.2832*i/ns;c.move_to(CX+(RI+2)*math.cos(b),CY+(RI+2)*math.sin(b));c.line_to(CX+(RI+28)*math.cos(b),CY+(RI+28)*math.sin(b))
            c.stroke()
        else:
            for g_ in frag:
                g_[0]+=g_[2]/30;g_[1]+=g_[3]/30;g_[3]+=900/30;g_[4]+=g_[5]/30;c.save();c.translate(g_[0],g_[1]);c.rotate(g_[4]);c.rectangle(-13,-26,26,52);c.set_source_rgb(*Bc);c.fill();c.restore()
        c.restore();tit(c,*tt)
        if fly:u=min(1,(t-T)/.25);txt(c,'IT OVERFLOWED!',540,1610,58*(.8+.2*ease(u)),hx('#ff6f7f'),True,u);txt(c,'how many balls was that?',540,1668,32,(.75,.75,.82),False,u)
        t_.fimq()
    t_.fecha();return dict(modo=modo,tema=tm['n'],titulo=tt[0],n=P.count(),dur=round(T+E,1),ok=P.count()>=dict(martelo=190,laminas=.6*NM,prensa=.6*NM)[modo])
# ============ anel
def anel(seed,out,parar=None):
    tm=TEMAS[(seed//6+seed)%len(TEMAS)]
    for tr in range(400):
        r=random.Random(seed*1000+tr);nr=r.choice([5,6,7]);R=[150+i*(RI+20-150)/(nr-1) for i in range(nr)];SG=[max(12,int(q/ r.choice([12,13]))) for q in R];al=[[True]*k for k in SG];rot=[r.uniform(-.25,.25)*(1 if i%2 else -1) for i in range(nr)];v=r.uniform(800,980);g=r.choice([0,260,420]);x,y=CX+r.uniform(-20,20),CY;a=r.uniform(0,6.28);vx,vy=v*math.cos(a),v*math.sin(a);tj=[];ev=[];t=0;fim=None;cd=0;hits=0;hh=1/240
        while t<56:
            t+=hh;vy+=g*hh;s=math.hypot(vx,vy);k=v/s;vx*=1+(k-1)*.02;vy*=1+(k-1)*.02;x+=vx*hh;y+=vy*hh;d=math.hypot(x-CX,y-CY);cd-=1
            for i in range(nr):
                if al[i] and abs(d-R[i])<17 and cd<=0:
                    b=(math.atan2(y-CY,x-CX)-rot[i]*t)%6.2832;w=6.2832/SG[i];j=int(b/w)%SG[i]
                    if al[i][j]:
                        nx,ny=(x-CX)/d,(y-CY)/d;vn=vx*nx+vy*ny
                        if (vn>0)==(d<R[i]):
                            vx-=2*vn*nx;vy-=2*vn*ny;q=r.uniform(-.22,.22);vx,vy=vx*math.cos(q)-vy*math.sin(q),vx*math.sin(q)+vy*math.cos(q);al[i][j]=False;ev.append((t,i,j,x,y));cd=4;break
            if int(t*30)>len(tj)-1:tj.append((x,y))
            if d>R[-1]+60:fim=t;break
        if fim and 29<fim<44 and len(ev)>70:break
    T=fim+3.6;som=Som(T);t_=Tela(out,T,som,parar);fundo(t_.bg,*tm['bg']);p=tm['pal'];C=[hx(p[i%5]) for i in range(nr)];tt=[('Will It Break Free?','every hit cracks the ring'),('Can It Escape?','every hit breaks a piece'),('How Long Until It Escapes?','every hit breaks a piece')][(seed//6)%3];al=[[True]*k for k in SG];k=0;pt=[];r=random.Random(seed);sh=0
    ne=len(ev)
    for f in range(int(T*FPS)):
        t=f/FPS;c=t_.ini()
        while k<ne and ev[k][0]<=t:
            _,i,j,x,y=ev[k];al[i][j]=False;som.tom(ev[k][0],nota(i*2+int(r.random()*3),220),.42,.24);sh=5
            for q in range(9):a=r.uniform(0,6.28);s=r.uniform(60,340);pt.append([x,y,s*math.cos(a),s*math.sin(a),f,C[i]])
            k+=1
        if abs(t-fim)<.017:som.fim(t,True);sh=18
        c.save();c.translate(r.uniform(-1,1)*sh,r.uniform(-1,1)*sh);sh*=.8;c.set_line_width(19)
        for i in range(nr):
            w=6.2832/SG[i];c.set_source_rgb(*C[i])
            for j in range(SG[i]):
                if al[i][j]:c.new_sub_path();c.arc(CX,CY,R[i],j*w+rot[i]*t+w*.09,(j+1)*w+rot[i]*t-w*.09)
            c.stroke()
        for q in range(16,-1,-1):
            g_=f-q
            if 0<=g_:
                x,y=tj[g_] if g_<len(tj) else (tj[-1][0]+(tj[-1][0]-tj[-2][0])*(g_-len(tj)+1),tj[-1][1]+(tj[-1][1]-tj[-2][1])*(g_-len(tj)+1));c.new_sub_path();c.arc(x,y,17*(1-q/19),0,7);c.set_source_rgba(1,1,1,1 if q==0 else .30*(1-q/17));c.fill()
        pt=[q for q in pt if f-q[4]<20]
        for q in pt:q[0]+=q[2]/30;q[1]+=q[3]/30;q[3]+=18;u=1-(f-q[4])/20;c.rectangle(q[0]-4*u,q[1]-4*u,8*u,8*u);c.set_source_rgba(*q[5],u);c.fill()
        c.restore();tit(c,*tt)
        if t>fim:u=min(1,(t-fim)/.25);txt(c,'IT BROKE FREE!',540,1610,58*(.8+.2*u),hx('#ffcf5c'),True,u);txt(c,'did you guess it?',540,1668,32,(.75,.75,.82),False,u)
        t_.fimq()
    t_.fecha();return dict(modo='anel',tema=tm['n'],titulo=tt[0],n=ne,dur=round(T,1))
# ============ cresce
def cresce(seed,out,parar=None):
    tm=TEMAS[(seed//6+seed)%len(TEMAS)]
    for tr in range(300):
        r=random.Random(seed*777+tr);x,y=CX-60,CY-120;q=20.;vx,vy=r.uniform(200,420)*r.choice([-1,1]),0;gr=r.uniform(7,10);add=r.uniform(2.6,4.4);G=r.uniform(900,1300);tj=[];ev=[];t=0;fim=None;hh=1/240;cd=0
        while t<60:
            t+=hh;vy+=G*hh;x+=vx*hh;y+=vy*hh;d=math.hypot(x-CX,y-CY);cd-=1
            if d>RI-q and d>1e-3:
                nx,ny=(x-CX)/d,(y-CY)/d;vn=vx*nx+vy*ny;x=CX+nx*(RI-q);y=CY+ny*(RI-q)
                if vn>0:
                    vx-=2*vn*nx;vy-=2*vn*ny;s=math.hypot(vx,vy);al_=max(620,1000-q*.6);vx*=al_/s;vy*=al_/s;w=r.uniform(-.12,.12);vx,vy=vx*math.cos(w)-vy*math.sin(w),vx*math.sin(w)+vy*math.cos(w)
                    if cd<=0:q+=add;ev.append((t,x+nx*q,y+ny*q));cd=6
            if int(t*30)>len(tj)-1:tj.append((x,y,q))
            if q>=RI-5:fim=t;break
        if fim and 29<fim<43:break
    T=fim+3.6;som=Som(T);t_=Tela(out,T,som,parar);fundo(t_.bg,*tm['bg']);tt=[('Will It Fit?','every bounce makes it bigger'),('How Big Can It Get?','every bounce makes it bigger'),('Perfect Fit Or Not?','every bounce makes it bigger')][(seed//6)%3];Bc=hx(tm['b']);k=0;sf=cr.ImageSurface(cr.FORMAT_ARGB32,W,H);sc=cr.Context(sf);h0=r.random();ond=[]
    for f in range(int(T*FPS)):
        t=f/FPS;x,y,q=tj[min(f,len(tj)-1)]
        if t>fim:u=min(1,(t-fim)/.3);x+=(CX-x)*u;y+=(CY-y)*u;q+=(RI-q)*u
        while k<len(ev) and ev[k][0]<=t:som.tom(ev[k][0],nota(min(16,2+k//7)+k%3,165),.36,.22);ond.append((f,));k+=1
        if abs(t-fim)<.017:som.fim(t,True)
        co=colorsys.hls_to_rgb((h0+t*.045)%1,.62,.9);sc.save();sc.arc(CX,CY,RI,0,7);sc.clip()
        if f%2==0:sc.new_sub_path();sc.arc(x,y,max(1,q-1.5),0,7);sc.set_source_rgba(0,0,0,.55);sc.fill_preserve();sc.set_line_width(3);sc.set_source_rgba(*co,.85);sc.stroke()
        sc.restore();c=t_.ini();c.arc(CX,CY,RI,0,7);c.set_source_rgba(0,0,0,.35);c.fill();c.set_source_surface(sf);c.paint_with_alpha(.55)
        g=cr.RadialGradient(x-q*.35,y-q*.4,q*.05,x,y,q);g.add_color_stop_rgb(0,*[v*.4+.6 for v in co]);g.add_color_stop_rgb(.45,*co);g.add_color_stop_rgb(1,*[v*.5 for v in co]);c.arc(x,y,q,0,7);c.set_source(g);c.fill()
        ond=[o for o in ond if f-o[0]<8];b=1+(.5*(1-(f-ond[-1][0])/8) if ond else 0);c.set_line_width(28);c.arc(CX,CY,RI+15,0,7);c.set_source_rgb(*[min(1,v*b) for v in Bc]);c.stroke();tit(c,*tt)
        if t>fim:u=min(1,(t-fim)/.25);txt(c,'PERFECT FIT!',540,1610,60*(.8+.2*u),hx('#7dffb0'),True,u);txt(c,f'it took {len(ev)} bounces',540,1668,32,(.75,.75,.82),False,u)
        t_.fimq()
    t_.fecha();return dict(modo='cresce',tema=tm['n'],titulo=tt[0],n=len(ev),dur=round(T,1))
# ============ copos
def copos(seed,out,parar=None):
    r=random.Random(seed*13+5);tm=TEMAS[(seed+seed//6)%len(TEMAS)];n=r.choice([7,8,9,9,10]);niv=r.choice(['HARD MODE','INSANE MODE','INSANE MODE','EXPERT MODE','99% FAIL THIS']);ym=880
    def forma(k,n):
        if k=='grade':
            cols=3 if n<=9 else 4;L=[(i%cols,i//cols) for i in range(n)];rows=(n-1)//cols+1;return [(540+(a-((min(cols,n-b*cols))-1)/2)*(300 if cols==3 else 240),ym+(b-(rows-1)/2)*250) for a,b in L]
        if k=='roda':return [(540,ym)]+[(540+385*math.sin(6.2832*i/(n-1)),ym-345*math.cos(6.2832*i/(n-1))) for i in range(n-1)]
        if k=='losango':
            ln={7:[1,2,1,2,1],8:[1,2,2,2,1],9:[1,2,3,2,1],10:[1,2,4,2,1]}[n];o=[]
            for b,m in enumerate(ln):o+=[(540+(a-(m-1)/2)*(420 if m==2 else 280 if m==4 else 400),ym+(b-2)*180) for a in range(m)]
            return o
        if k=='ondas':return [(540+(i-(n-1)/2)*(900/(n)),ym+190*math.sin(i*1.9)) for i in range(n)]
    esc=.92 if n<=9 else .82;fs=['grade','roda','losango','ondas'];cur=forma('grade',n);pos=list(range(n));alvo=r.randrange(n)
    t0=2.6;TS=r.uniform(17.5,20.5);mv=[];t=t0;beat=.62;slots=cur[:];lugar=list(range(n)) # lugar[copo]=slot
    while t<t0+TS:
        u=(t-t0)/TS;d=.60-.30*u;ult=t+d+.4>=t0+TS;b=slots
        if ult or r.random()<.30:
            nf=forma(r.choice(['losango','grade','roda']) if ult else r.choice(fs),n);pr=list(range(n));r.shuffle(pr);nl=[pr[k] for k in lugar];d*=1.5
        else:
            nf=slots;nl=lugar[:];m=r.choice([1,2,2,3]) if u>.25 else r.choice([1,1,2]);q=list(range(n));r.shuffle(q)
            if alvo not in q[:2*m] and r.random()<.75:q.remove(alvo);q.insert(0,alvo)
            if r.random()<.35:
                g=q[:min(n,3+m)];z=[nl[a] for a in g];z=z[1:]+z[:1]
                for a,v in zip(g,z):nl[a]=v
            else:
                for i in range(m):a,b_=q[2*i],q[2*i+1];nl[a],nl[b_]=nl[b_],nl[a]
        mv.append((t,d,[slots[k] for k in lugar],[nf[k] for k in nl],[r.choice([-1,1])*r.uniform(.10,.26) for _ in range(n)]));slots=nf;lugar=nl;t+=d+.05*(1-u)
    ts=t;q0=ts+.5;NQ=7;tr=q0+NQ;T=tr+3.2;som=Som(T);t_=Tela(out,T,som,parar);fundo(t_.bg,*tm['cbg'],cy=.47)
    fim=mv[-1][3];od=sorted(range(n),key=lambda i:(round(fim[i][1]/40),fim[i][0]));num={c_:k+1 for k,c_ in enumerate(od)}
    co=hx(tm['cor']);cw,ch=92*esc,118*esc
    def copo(c,x,y,al=0):
        c.save();c.translate(x,y);c.scale(1,.22);c.arc(0,ch*.5/.22,cw*(.72-.1*min(1,al/100)),0,7);c.restore();c.set_source_rgba(0,0,0,.42);c.fill();y-=al
        g=cr.LinearGradient(x-cw/2,0,x+cw/2,0);g.add_color_stop_rgb(0,*[v*.62 for v in co]);g.add_color_stop_rgb(.22,*[min(1,v*.75+.32) for v in co]);g.add_color_stop_rgb(.5,*co);g.add_color_stop_rgb(1,*[v*.42 for v in co])
        c.move_to(x-cw*.36,y-ch/2);c.line_to(x+cw*.36,y-ch/2);c.line_to(x+cw*.5,y+ch/2-6);c.curve_to(x+cw*.3,y+ch/2+9,x-cw*.3,y+ch/2+9,x-cw*.5,y+ch/2-6);c.close_path();c.set_source(g);c.fill();c.save();c.translate(x,y-ch/2);c.scale(1,.30);c.arc(0,0,cw*.36,0,7);c.restore();c.set_source_rgb(*[v*.25+.74 for v in co]);c.fill()
    def bol(c,x,y):q=19*esc;g=cr.RadialGradient(x-6,y-7,2,x,y,q);g.add_color_stop_rgb(0,1,.92,.72);g.add_color_stop_rgb(.4,1,.55,.12);g.add_color_stop_rgb(1,.60,.22,0);c.arc(x,y,q,0,7);c.set_source(g);c.fill()
    for i in range(7):som.last=-1;som.tom(.25+i*.27,700,.20,.03)
    for (a,d,*_),i in zip(mv,range(999)):som.sopro(a,d*1.1,.10);som.bum(a+d*.5,[54,58,65][i%3],.42,.10)
    for i in range(NQ):som.last=-1;som.tom(q0+i,520 if i<NQ-1 else 780,.30,.07)
    som.fim(tr+.25,True)
    for f in range(int(T*FPS)):
        t=f/FPS;c=t_.ini();k=None
        for m in mv:
            if m[0]<=t:k=m
        if k is None:pp=[mv[0][2][i] for i in range(n)]
        else:
            u=ease(min(1,(t-k[0])/k[1]));pp=[]
            for i in range(n):(x0,y0),(x1,y1)=k[2][i],k[3][i];b=4*u*(1-u)*k[4][i];pp.append((x0+(x1-x0)*u-(y1-y0)*b,y0+(y1-y0)*u+(x1-x0)*b))
        al=95*(1-ease(max(0,min(1,(t-1.75)/.5)))) if t<t0 else (95*ease(max(0,min(1,(t-tr)/.4))) if t>tr else 0)
        for i in sorted(range(n),key=lambda i:pp[i][1]):
            x,y=pp[i]
            if i==alvo and al>1:bol(c,x,y+ch*.40)
            copo(c,x,y,al if i==alvo else 0)
        if t>q0-.3:
            for i in range(n):
                x,y=pp[i];u=min(1,(t-q0+.3)/.3);y-=ch*.5+44+(al if i==alvo else 0);c.arc(x,y,25*u,0,7);c.set_source_rgb(*((1,1,1) if not(t>tr and i==alvo) else hx('#ffd84d')));c.fill();txt(c,str(num[i]),x,y+11*u,30*u+.1,(.05,.05,.08))
        txt(c,niv,540,282,62,(1,1,1))
        if t<t0:txt(c,'follow the orange ball',540,340,32,(.80,.84,.88),False)
        if q0<t<tr:
            txt(c,'WHERE DO YOU',540,1530,62,hx('#ffd84d'));txt(c,'THINK IT IS?',540,1606,62,hx('#ffd84d'));txt(c,'comment the number',540,1672,33,(.86,.88,.90),False);s=NQ-int(t-q0);c.arc(540,1750,40,0,7);c.set_source_rgb(*hx('#ffd84d'));c.fill();txt(c,str(s),540,1765,40,(.05,.06,.08))
        if t>tr+.2:u=min(1,(t-tr-.2)/.25);txt(c,f'IT WAS NUMBER {num[alvo]}!',540,1570,58*(.8+.2*u),hx('#ffd84d'),True,u);txt(c,'did you get it right?',540,1632,33,(.86,.88,.90),False,u)
        t_.fimq()
    t_.fecha();return dict(modo='copos',tema=tm['n'],titulo=niv,n=n,resposta=num[alvo],dur=round(T,1))
FN=dict(copos=copos,anel=anel,cresce=cresce)
def faz(m,s,o,parar=None):return FN[m](s,o,parar) if m in FN else multidao(m,s,o,parar)
if __name__=='__main__':
    m,s,o=sys.argv[1],int(sys.argv[2]),sys.argv[3];q=[int(float(x)*FPS) for x in sys.argv[4:]];print(json.dumps(faz(m,s,o,q or None),ensure_ascii=False))
