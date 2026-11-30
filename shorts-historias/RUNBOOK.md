# Runbook — agente noturno de Shorts (canal de histórias reais, Amber Noir)

Cada execução produz **uma história completa em 2 Shorts** (Parte 1 e Parte 2), em português do Brasil, no padrão da Parte 1 do Yamaguchi, e entrega pro usuário revisar de manhã.

## 0. Preparar o ambiente
```bash
git clone -b shorts-historias https://github.com/isaquealves8899-create/reels-autopilot.git ~/rp
cd ~/rp/shorts-historias
pip install --break-system-packages faster-whisper pillow numpy 2>/dev/null | tail -1
which ffmpeg && fc-list | grep -qi "noto sans" && echo ok
```
O pipeline é `make_short.py`; os sons ficam em `sound/`; o histórico de temas em `historias_feitas.md`.

## 1. Escolher a história
- Leia `historias_feitas.md` e **não repita** tema.
- Use a próxima da lista "Fila" de `historias_feitas.md`; se a fila acabar, escolha uma história real, verificável e impressionante (sobreviventes, desastres, mistérios históricos), dando prioridade a histórias brasileiras.
- Pesquise na web (2 a 4 fontes confiáveis) e anote datas, números e nomes. Nada inventado.

## 2. Roteiro
Para cada parte (60 a 80 s de narração, ~2,6 palavras/s depois da edição = ~150 a 190 palavras no roteiro):
- **Gancho** (texto separado, 1 a 3 frases curtas, o fato mais chocante). Ex.: "Esse homem sobreviveu a DUAS bombas atômicas! Hiroshima... e Nagasaki. Em apenas três dias."
- **Corpo**: contexto → escalada (cada fato pior que o anterior) → virada cortada no suspense.
- Parte 1 termina com: "Comenta parte dois, que eu te conto o que aconteceu."
- Parte 2 abre com recapitulação-gancho ("Ele tinha acabado de sobreviver a Hiroshima... e agora estava a 3 km da segunda bomba.") e termina com: "Segue pra mais histórias reais como essa."
- Escreva números por extenso no roteiro (a voz lê melhor).

## 3. Narração (Real Oficial)
Para cada parte, 2 áudios: gancho e corpo.
`ro_estimate_voice` (stock_voice `male-narrator`, language `pt-BR`, text) → `ro_confirm_spend` → `ro_get_voice_job` → `curl -sSL -o hook.mp3 "<media_url>"` (e `body.mp3`).
O usuário já aprovou gastar com voz, imagens e vídeos deste canal; os termos de vídeo de IA (`ai_video_terms`) também já foram aceitos por ele.

## 4. Imagens e animações (Real Oficial)
Por parte: **9 imagens** (`gpt-image-2`, quality `low`, 9:16) e **6 animações** (`minimax-h3-turbo`, 5 s, 9:16, a partir das imagens, com `accept_terms:["ai_video_terms"]`).
Toda descrição começa com:
```
Amber Noir illustrated style, cinematic warm amber lighting, deep shadows, stick figure characters with solid black round heads and two white oval eyes, thin black limbs, period clothing, painterly background, film grain, 9:16 vertical, no text
```
Regras: nunca rosto humano realista (se aparecer, gere de novo), personagens sempre adultos, protagonista com um detalhe fixo entre as cenas. A primeira cena da Parte 1 é a mais explosiva da história (ação no primeiro quadro funcionou melhor que close de rosto).
Faça uma pedida por vez e confirme logo (os orçamentos expiram em minutos; há limite de taxa). Baixe sempre com `curl -sSL` (a URL redireciona). Confira cada imagem com Read antes de animar.

## 5. Montagem
Pasta por parte: `work/p1/` com `hook.mp3`, `body.mp3`, `img/`, `vid/` e `part.json` (formato documentado no topo de `make_short.py`; exemplo em `exemplo_part.json`).
- `hook_text` e `body_text` = o roteiro exato (corrige as legendas).
- `hook_big`: 3 a 4 palavras grandes em amarelo no gancho.
- `shots`: um plano a cada frase ou meia frase; `"at"` = palavras distintas da narração (evite começar por números). Gancho: cortes a cada ~1 s com `shake`. Último plano: `"@cta"` com `lastframe:` + `flare`.
- `sfx`: boom/flash no início (boom ≤ 0,4), efeitos nos momentos-chave.
```bash
python3 -I make_short.py work/p1/part.json work/p1
```
Se der "frase não encontrada", a mensagem mostra o texto transcrito: ajuste o `"at"` e rode de novo.

## 6. Revisar (obrigatório)
Abra `<out>_sheet.png` com Read e, se precisar, extraia quadros do gancho (`ffmpeg -vf fps=2,tile`). Confira: ação no primeiro quadro, nenhum quadro parado por mais de 2 s, legendas legíveis e fora das bordas, CTA centralizado, nenhum rosto realista. Corrija e renderize de novo.

## 7. Entregar
1. Suba cada vídeo na Real Oficial: `ro_start_upload` (video/mp4, tamanho exato) → `curl -X PUT` com os cabeçalhos devolvidos → `ro_complete_upload` → `ro_import_upload` (title = título do vídeo). Anote os `clip_id`.
2. Mande os 2 MP4 com `SendUserFile` (status `proactive`).
3. Mande com `SendUserMessage` o resumo da manhã:
   - história escolhida e fontes;
   - para cada parte: título (`Ele sobreviveu a ___ (Parte X)`), descrição com "Comenta PARTE 2" e 3 a 5 hashtags (#historiareal #curiosidades + tema), `clip_id`;
   - créditos da Real Oficial gastos e saldo (`ro_whoami`).
4. Acrescente a história em `historias_feitas.md` e faça commit/push na branch `shorts-historias`.

## 8. Agendar (só quando o usuário aprovar)
**Nunca publique ou agende sem o usuário aprovar na conversa.** Quando ele responder (ex.: "aprovo"), e se as contas do canal estiverem conectadas (`ro_list_social_accounts`):
`ro_preview_publication` (mode `at`, Parte 1 às 19h e Parte 2 às 19h do dia seguinte, timezone `America/Sao_Paulo`, `ai_generated: true`, TikTok com a privacidade que o usuário escolher) → mostre o resumo → `ro_confirm_publishing` só depois do "sim" dele.
Se as contas ainda não existirem, diga isso e deixe os clipes importados prontos.
