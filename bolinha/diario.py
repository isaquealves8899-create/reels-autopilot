"""Cria as 2 bolinhas de um dia. uso: python3 diario.py AAAA-MM-DD pasta   -> pasta/bolinha_1.mp4 (simulacao), bolinha_2.mp4 (copos) e bolinhas.json"""
import sys,json,subprocess,os,random
from datetime import date
D=date.fromisoformat(sys.argv[1]);O=sys.argv[2];os.makedirs(O,exist_ok=True);n=(D-date(2026,12,28)).days;HERE=os.path.dirname(os.path.abspath(__file__));r=random.Random(D.toordinal())
if not os.path.exists(HERE+'/phys.so'):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC',HERE+'/phys.c','-o',HERE+'/phys.so','-lm'],check=True)
ORD=['prensa','laminas','anel','martelo','cresce']
LEG={'prensa':['Can the press handle it? Every crush makes 3 more 😳','This press got out of control fast 😳 How many balls did you count?','Too many balls, one press. Who wins? 👇'],
'laminas':['Guess the final count before it breaks 👇','Every hit makes 2 more. Wait for the ending 😮','It starts with 4 balls. How many at the end? 👇'],
'anel':['Every hit breaks a piece 💥 Will it escape?','How many seconds until it breaks free? Guess first 👇','Watch it escape… or not 😳'],
'martelo':['Every hit splits a ball 🔴➡️🔴🔴 Will it overflow?','One ball. One hammer. What could go wrong? 😳','Wait for the ending 😮 How many balls was that?'],
'cresce':['Every bounce makes it bigger 🔵➡️🔵🔵 Will it fit?','Perfect fit or not? Guess before the end 👇','How many bounces until it fills the circle? 👇'],
'copos':['Where is the ball? Comment your guess 👇','Only 1% can follow the ball 👀 What number was it?','Insane mode 😵‍💫 Which cup is it? 👇','Follow the orange ball. Where did it stop? 👇','Did your eyes keep up? Comment the number 👇','Watch once. No replay. Which cup? 👀']}
TAG={'copos':['#braintest #oddlysatisfying #puzzle #focus','#eyetest #braintest #challenge #satisfying','#puzzle #challenge #focus #oddlysatisfying'],'x':['#oddlysatisfying #simulation #physics #satisfying','#satisfying #physics #simulation #asmr','#physics #oddlysatisfying #asmr #simulation']}
out=[]
for k,m in((1,ORD[n%5]),(2,'copos')):
    for t in range(6):
        s=D.toordinal()*7%100003+k*50021+t*911+n;p=f'{O}/bolinha_{k}.mp4';j=json.loads(subprocess.run([sys.executable,HERE+'/bola.py',m,str(s),p],capture_output=True,text=True,check=True).stdout)
        if j.get('ok',True):break
    q=TAG['copos' if m=='copos' else 'x'];L=LEG[m];w=n if m=='copos' else n//5
    out.append(dict(arquivo=p,modo=m,titulo=j['titulo'],legenda=L[w%len(L)]+'\n\n'+q[w%len(q)],dur=j['dur'],info=j))
json.dump(out,open(O+'/bolinhas.json','w'),ensure_ascii=False,indent=1);print(json.dumps(out,ensure_ascii=False,indent=1))
