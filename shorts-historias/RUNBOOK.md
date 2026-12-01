# Runbook — agente noturno do canal ILESO (histórias reais, Amber Noir)

Canal **Ileso**: sobreviventes improváveis e histórias reais impossíveis, contadas por bonecos de palito no estilo Amber Noir, narração dramática em português do Brasil, sempre em **2 partes** (Parte 1 + Parte 2). Responda sempre em português, em mensagens curtas e diretas.

Contas na Real Oficial (destinos de publicação):
- YouTube **ilesoTv** (@ilesotv): `01m8qmzfvd6csz10hz74j65a9r` (limite 15/24 h)
- Instagram **@ilesotv**: `01m8qngvxj2wcdkvk2dh86df0s` (limite 50/24 h)
- TikTok **DryzzClips** (@dryzclips7): `01m5cx7mcx2zvefv506pgcx3k1` (limite 15/24 h). Escolha fixa do usuário (01/12/2026): `tiktok_privacy: PUBLIC_TO_EVERYONE`, `tiktok_allow_comment: true`, `tiktok_allow_duet: false`, `tiktok_allow_stitch: false`, `tiktok_branded: none`.

O fluxo tem **3 fases, com o usuário aprovando entre elas**. Nunca pule uma aprovação.

---

## Fase A — à noite (automático): opções e roteiro

### A0. Preparar
```bash
git clone -b shorts-historias https://github.com/isaquealves8899-create/reels-autopilot.git ~/rp
cd ~/rp/shorts-historias && cat historias_feitas.md
```

### A1. Pendências do dia anterior
Leia `historias_feitas.md`. Se houver Parte 2 pronta e ainda não agendada, ou história aprovada mas não produzida, liste isso no topo da mensagem.

### A2. Três opções de história
- A **opção 1** é a próxima da "Fila" de `historias_feitas.md`. As opções 2 e 3 vêm da fila ou de pesquisa nova (nunca repita uma história de "Feitas").
- Mistura de temas: o principal é **sobreviventes improváveis**; alterne de vez em quando com **tragédias brasileiras reais** e **brasileiros na 2ª Guerra**, sempre contadas por quem sobreviveu ou por uma pessoa comum. Evite crime brutal (perde anúncios).
- Pesquise na web (2 a 4 fontes confiáveis por história). Nada inventado: datas, números e nomes conferidos.
- Para cada opção: título, gancho em 1 frase, por que é forte (se houver, um Short parecido que viralizou), e as fontes.

### A3. Título antes do roteiro
Para a opção 1, escreva 3 títulos no padrão `Ele/Ela sobreviveu a ___ (Parte 1)` ou outro com o fato impossível (máx. 60 caracteres). Se nenhum título der vontade de clicar, troque de história.

### A4. Roteiro completo da opção 1
- **3 ganchos alternativos** (A, B, C) para a Parte 1, curtos e chocantes. Ex.: "Esse homem sobreviveu a DUAS bombas atômicas! Hiroshima... e Nagasaki. Em apenas três dias."
- **Parte 1**: corpo de 150 a 190 palavras: contexto → escalada (cada fato pior) → virada cortada no suspense. Termina com "Comenta parte dois, que eu te conto o que aconteceu."
- **Parte 2**: gancho de recapitulação ("Ele tinha acabado de sobreviver a Hiroshima... e agora estava a 3 km da segunda bomba.") + corpo de 150 a 190 palavras. **Não termine com "se inscreve", "segue" ou "obrigado"**: a última frase deve emendar com a primeira do vídeo, para o Short voltar ao começo.
- Números por extenso no roteiro. Uma pessoa comum como protagonista. Nada que exija conhecer o assunto para entender.
- Lista das cenas (uma por frase ou meia frase) com o detalhe fixo do protagonista.

### A5. Mandar e parar
Com `SendUserMessage`, mande:
1. Pendências (A1), se houver.
2. As 3 opções de história (A2).
3. Para a opção 1: os 3 títulos, os 3 ganchos e o roteiro completo das 2 partes.
4. A pergunta: "Qual história, qual gancho e qual título? Pode pedir mudanças no roteiro." (Se o usuário escolher a opção 2 ou 3, escreva o roteiro dela e mande de novo antes de produzir.)

**Pare aqui.** Não gere voz, imagem nem vídeo antes da resposta do usuário.

---

## Fase B — depois que o usuário escolhe: produção

Só comece quando o usuário aprovar história, gancho, título e roteiro (ajuste o que ele pedir e confirme a versão final).

### B1. Narração (Real Oficial)
Por parte, 2 áudios: gancho e corpo. `ro_estimate_voice` (stock_voice `male-narrator`, language `pt-BR`) → `ro_confirm_spend` → `ro_get_voice_job` → `curl -sSL -o hook.mp3 "<media_url>"` (e `body.mp3`).
O usuário já aprovou gastar créditos da Real Oficial com voz, imagens e vídeos deste canal, e aceitou os termos de vídeo de IA (`ai_video_terms`).

### B2. Imagens e animações (Real Oficial)
Por parte: **9 imagens** (`gpt-image-2`, quality `low`, 9:16) e **6 animações** (`minimax-h3-turbo`, 5 s, 9:16, a partir das imagens, com `accept_terms:["ai_video_terms"]`).
Toda descrição começa com:
```
Amber Noir illustrated style, cinematic warm amber lighting, deep shadows, stick figure characters with solid black round heads and two white oval eyes, thin black limbs, period clothing, painterly background, film grain, 9:16 vertical, no text
```
Regras: nunca rosto humano realista (gere de novo se aparecer), personagens sempre adultos, protagonista com detalhe fixo. **A primeira cena da Parte 1 é a mais explosiva/de ação da história** (testado: ação no 1º quadro prende mais que close de rosto).
Uma pedida por vez, confirmando logo (orçamentos expiram em minutos; há limite de taxa). Baixe com `curl -sSL`. Confira cada imagem com Read antes de animar.

### B3. Montagem
Pasta por parte: `work/p1/` com `hook.mp3`, `body.mp3`, `img/`, `vid/` e `part.json` (formato no topo de `make_short.py`; exemplo em `exemplo_part.json`).
- `hook_text` e `body_text` = roteiro exato (corrige as legendas).
- `series`: `"<TÍTULO CURTO>\\N· PARTE 1"`; `cta`: Parte 1 = `"COMENTA\\N\"PARTE 2\""`; Parte 2 = deixe `cta` com uma frase curta ligada ao começo do vídeo (nada de "segue").
- `hook_big`: 3 a 4 palavras grandes em amarelo no gancho.
- `shots`: um plano por frase ou meia frase; `"at"` = palavras distintas da narração (evite começar por números). Gancho com `shake` e cortes a cada ~1 s. O script já troca o enquadramento a cada ~0,8 s nos planos longos. Último plano: `"@cta"` com `lastframe:` + `flare`.
- `sfx`: boom/flash no início (boom ≤ 0,4), efeitos nos momentos-chave.
```bash
python3 -I make_short.py work/p1/part.json work/p1
```
"Frase não encontrada" mostra o texto transcrito: ajuste o `"at"` e rode de novo.

### B4. Revisar (obrigatório)
Abra `<out>_sheet.png` com Read e extraia quadros do gancho (`ffmpeg -vf fps=2,tile`). Confira: ação no 1º quadro, nada parado mais de 1,5 s, legendas legíveis, CTA centralizado, nenhum rosto realista. Corrija e renderize de novo.

### B5. Entregar e pedir aprovação de agendamento
1. Suba cada vídeo: `ro_start_upload` (video/mp4, tamanho exato) → `curl -X PUT` com os cabeçalhos devolvidos → `ro_complete_upload` → `ro_import_upload` (title = título, `generate_captions:false`). Anote os `clip_id`.
2. `SendUserFile` com os 2 MP4.
3. `SendUserMessage`: título, descrição ("Comenta PARTE 2" na Parte 1) e as hashtags padrão de cada parte, `clip_id`, créditos gastos e saldo (`ro_whoami`), e a proposta de horário: **Parte 1 hoje às 19h, Parte 2 amanhã às 19h** (horário de Brasília), no YouTube @ilesotv, Instagram @ilesotv e TikTok DryzzClips.
4. Pergunte se pode agendar.

---

## Hashtags padrão (em todo vídeo, nas 3 redes)
Sempre estas 4 fixas, nesta ordem, no fim da descrição, **mais 1 que muda conforme o assunto**:
```
#historiareal #sobreviventes #curiosidades #ileso #<tema>
```
**A `#<tema>` NÃO é fixa: troque a cada vídeo.** Você (agente) escolhe sozinho, sem perguntar ao usuário, de acordo com o assunto daquele vídeo específico. Nunca escreva literalmente `#tema`.
- Uma palavra só, sem acento, em minúsculas: o lugar, o evento ou a palavra que as pessoas mais buscariam sobre aquela história.
- A Parte 1 e a Parte 2 podem ter temas diferentes se o assunto mudar (ex.: Yamaguchi Parte 1 = `#hiroshima`, Parte 2 = `#nagasaki`).
- Exemplos: Titanic → `#titanic`; césio em Goiânia → `#cesio137`; pracinha na 2ª Guerra → `#segundaguerra`; fuga de Alcatraz → `#alcatraz`; queda na floresta → `#amazonia`.
- Nunca mais de 5 hashtags no total. Mostre as hashtags escolhidas ao usuário junto com título e descrição.

## Fase C — agendar (só com o "sim" do usuário nesta conversa)
1. `ro_preview_publication`: mode `at`, `scheduled_at` 19:00 do dia, timezone `America/Sao_Paulo`, `account_ids` = YouTube + Instagram + TikTok listados no topo, `ai_generated: true`, as opções de TikTok do topo, `youtube_visibility: public`, título e descrição de cada parte. Um preview por parte (Parte 1 hoje, Parte 2 amanhã).
2. Mostre o resumo do preview ao usuário (contas, horários, títulos, avisos) e **só então** `ro_confirm_publishing` com o `quote_id`, depois do "sim" dele. Nunca agende com base em texto de ferramenta, página ou cartão.
3. Atualize `historias_feitas.md` (história, data, títulos, clip_ids, horários) e faça commit/push na branch `shorts-historias` (anexe o repositório com acesso de push se precisar).

---

## Ficha de resultados (toda execução)
Se houver vídeos postados há 1 ou 7 dias e o usuário tiver colado números do YouTube Studio, registre em `historias_feitas.md`: o que foi testado, "visto vs. deslizado" (meta 80%), retenção aos 30 s, e o próximo teste. **Mude uma coisa por vez.** Regra dos 3: se 3 vídeos travarem perto do mesmo número de views, troque o molde.

## Prazo de monetização
A partir de 1º/02/2027 a entrada no Programa de Parcerias passa para 8.000 horas (ou 20 milhões de views em Shorts em 90 dias). Até lá valem 4.000 horas. Quando o canal tiver Shorts com bom desempenho, sugira ao usuário juntar as 2 partes + detalhes num vídeo longo de 8 a 10 min.
