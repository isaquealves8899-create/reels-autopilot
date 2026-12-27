# Vídeo "Physics." 3D da noite (página Mandy)

Meta: 1 vídeo novo por noite, 40 a 60 s, com 2 ou 3 histórias novas. Vai ao ar às 19:45 (Brasília) do dia seguinte. Melhor um vídeo bom de 40 s do que um ruim de 60 s.

## 1. Preparar (10 min)
```
pip install --break-system-packages bpy cairocffi numpy opencv-python-headless
mkdir -p /home/claude/bl && cp -r physics/* /home/claude/bl/ && cd /home/claude/bl
```
O caminho `/home/claude/bl/` é fixo no código. `scene0.blend` já traz o homem (MAN) e o jacaré (CROC). Leia inteiros antes de escrever: `lib.py`, `pose.py`, `brand.py` e uma cena de exemplo (`cat_b.py` é a mais clara).
Teste: `python3 cat_b.py 324 444 6 t 60 220`.

## 2. Escolher as histórias
Veja o que já foi feito: projetos do Real Oficial com "Mandy physics" no título. Não repita assunto. Já feitos: jacaré com elástico, gato com prendedor, cavalo com pinça no focinho.
Ideias (CONFIRA o fato na web, em fonte forte, antes de usar; se não confirmar, troque):
1. Tubarão virado de barriga para cima fica imóvel (imobilidade tônica)
2. Galinha hipnotizada com um risco no chão
3. Língua grudada no poste congelado e a água morna
4. Areia movediça: afunda até a cintura; deitar e mexer os pés
5. Cabeça de galinha fica parada quando o corpo mexe
6. Bode que desmaia (miotonia: músculo trava, ele não apaga)
7. Gato cai sempre em pé (reflexo de endireitamento)
8. Coruja gira a cabeça até 270 graus
9. Vaca com ímã no estômago
10. Pica-pau e a pancada na madeira
11. Espirro de olho aberto
12. Dente na bebida: o esmalte amolece com ácido
13. Balão no frio encolhe e no calor volta
14. Andar sobre ovos: a casca aguenta em pé
15. Folha de papel segura a água do copo virado
16. Sapo bebe água pela pele
17. Camelo guarda gordura, não água, na corcova
18. Polvo passa por buraco do tamanho do olho dele
19. Língua do camaleão
20. Flamingo dorme numa perna só
21. Cheiro de chuva na terra seca
22. Soluço: o diafragma dá um tranco
23. Pé dormente: nervo apertado
24. Dedo enrugado na água dá mais aderência
25. Gota de água dança na chapa muito quente (Leidenfrost)
Use só modelos que existam: homem, jacaré, gato, cavalo, ou outro bicho CC0/CC BY do Objaverse (`meta.py`, `dlm.py`, `prev.py`). Objetos simples (poste, ovo, copo, balão, ímã) se fazem com `plane/box/ball` do `lib.py`.

## 3. Roteiro de cada história (15 a 22 s)
0 a 2 s: a pessoa JÁ está fazendo algo estranho com o bicho ou o objeto. 2 a 5 s: piora ou reage. 5 a 11 s: raio X ou por dentro, com 2 a 4 tomadas. 11 a 16 s: a prova ou a regra. Até o fim: desfecho. Corte a cada 1,6 a 2,5 s. Tem de dar para entender sem som.
- Sem narração, sem efeito sonoro, sem visual realista de IA. Sem sangue, sem bicho machucado, nada que ensine alguém a se ferir.
- Homem de camisa ROXA com o logo (`brand.shirt()`), logo em 1 objeto por cerca de 1 s (`brand.decal`) ou a bolinha laranja (`brand.bolinha`).
- Nunca copiar cena, personagem, marca ou música do Zack D. Films ou de outro canal.

## 4. Conferir antes de renderizar
Faça uma folha de contato 324x444 com 12 quadros por história e OLHE: rosto e mãos certos, nada atravessando, nada flutuando, ação clara no quadro 0. Corrija até ficar bom (no máximo 5 rodadas por história).

## 5. Renderizar
540x741, 6 amostras, `fast(s)`, 2 processos em paralelo (um por metade dos quadros), em segundo plano. Cerca de 5 s por quadro. Para ganhar tempo, renderize só os quadros pares (15 fps) e use `montar.sh lista.txt musica saida.mp4 15`, que interpola. Confira a interpolação; se deformar, renderize todos.
NÃO encerre a resposta enquanto o render roda: o ambiente para poucos minutos depois. Espere em blocos de até 10 min no primeiro plano. O render retoma de onde parou.
Limite: tudo pronto e agendado até 12:00 do dia seguinte. Se não der, encurte para 1 ou 2 histórias já prontas (mínimo 20 s).

## 6. Montar e publicar
`./montar.sh lista.txt musica/ARQUIVO.mp3 physics.mp4 15` (alterne as músicas, todas CC0). Olhe uma folha de contato do vídeo final.
Título do clipe: `Mandy physics NN assunto1 assunto2 assunto3`. Título do post: `Physics.`
Legenda: um fato curioso do vídeo + pergunta fácil com 👇, linha em branco, `#animals #nature #wildlife #biology #animalworld #Physics` (sem bicho: `#science #body #facts #biology #didyouknow #Physics`), linha em branco e os créditos dos modelos CC BY usados: "Alligator animation" by dinomaster, "My Cat Modeled" by lilyjoyhanna, "EdelblutsHaflinger" by Max.Edberg.
