#!/usr/bin/env python3
"""Monta um Short Amber Noir a partir de um story JSON + assets.

Uso: python3 make_short.py <part.json> <workdir>
O workdir precisa ter: hook.mp3, body.mp3 (narrações Real Oficial), img/*.png, vid/*.mp4.
Sons ficam em ../sound (junto deste script). Saída: <workdir>/<out>.mp4

part.json:
{
  "out": "yamaguchi_p1",
  "series": "O HOMEM QUE SOBREVIVEU\\NA DUAS BOMBAS · PARTE 1",
  "cta": "COMENTA\\N\\"PARTE 2\\"",
  "hook_end": 7.95,                      # opcional: corta o hook.mp3 aqui (s)
  "hook_big": [ {"at": "duas", "text": "2 BOMBAS\\NATÔMICAS"}, {"at": "Hiroshima", "text": "HIROSHIMA"} ],
  "shots": [                             # em ordem; "at" = palavra/frase onde o plano começa
    {"at": "@0", "src": "vid/blast.mp4", "inp": 2.25, "speed": 0.8, "shake": true},
    {"at": "Hiroshima", "src": "vid/office.mp4", "inp": 0.35},
    {"at": "Agosto de", "src": "img/dorm.png", "zoom": [1.15, 1.45], "focus": [0.4, 0.55]},
    {"at": "olhou pela", "src": "vid/window.mp4"},
    {"at": "@cta", "src": "lastframe:vid/window.mp4", "zoom": [1.0, 1.08], "flare": true}
  ],
  "sfx": [ {"at": "@0", "file": "boom.wav", "gain": 0.38}, {"at": "clarão", "file": "flash-swell.wav", "gain": 0.3} ]
}
"at": texto (primeira ocorrência depois do plano anterior; ignora acentos/pontuação),
"@0" início, "@body" começo da história, "@cta" 0,2 s antes do fim da fala da última frase,
"@last:N" N segundos antes do fim. Planos com mais de 1,2 s ganham troca de enquadramento a cada ~0,8 s (regra: algo novo na tela ~13 vezes a cada 10 s).
"""
import json, os, re, subprocess, sys, unicodedata
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SOUND = os.path.join(HERE, 'sound')
FPS, SP, KEEP, GAP, TAIL = 30, 1.2, 0.22, 0.12, 0.9

def run(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

def silences(path, d=0.28):
    o = subprocess.run(['ffmpeg', '-i', path, '-af', f'silencedetect=n=-35dB:d={d}', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)', o)],
                    [float(x) for x in re.findall(r'silence_end: ([\d.]+)', o)]))

def keep_intervals(t0, t1, sil):
    iv, cur = [], t0
    for s, e in sil:
        if e <= t0 or s >= t1: continue
        s, e = max(s, t0), min(e, t1)
        if e - s > KEEP:
            iv.append((cur, s + KEEP / 2)); cur = e - KEEP / 2
    iv.append((cur, t1))
    return [(a, b) for a, b in iv if b - a > 0.01]

def mapper(iv, offset):
    def M(t):
        acc = 0.0
        for a, b in iv:
            if t <= a: return offset + acc / SP
            if t <= b: return offset + (acc + t - a) / SP
            acc += b - a
        return offset + acc / SP
    return M

def cut_concat(src, iv, out):
    f = ';'.join(f'[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={max(0,b-a-0.012):.3f}:d=0.012[a{i}]' for i, (a, b) in enumerate(iv))
    f += ';' + ''.join(f'[a{i}]' for i in range(len(iv))) + f'concat=n={len(iv)}:v=0:a=1,atempo={SP}[o]'
    run('-i', src, '-filter_complex', f, '-map', '[o]', '-ar', '48000', '-ac', '1', out)

_model = None
def words_of(path):
    global _model
    from faster_whisper import WhisperModel
    if _model is None:
        _model = WhisperModel('small', compute_type='int8')
    a = np.frombuffer(subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', '16000', '-']), np.int16).astype(np.float32) / 32768
    segs, _ = _model.transcribe(a, language='pt', word_timestamps=True)
    return [dict(w=w.word.strip(), s=w.start, e=w.end) for sg in segs for w in sg.words]

NUM = {'um': '1', 'uma': '1', 'dois': '2', 'duas': '2', 'tres': '3', 'quatro': '4', 'cinco': '5', 'seis': '6', 'sete': '7',
       'oito': '8', 'nove': '9', 'dez': '10', 'onze': '11', 'doze': '12', 'vinte': '20', 'trinta': '30', 'pra': 'para', 'pro': 'para o'}
def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = re.sub(r'[^a-z0-9 ]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))
    return ' '.join(NUM.get(t, t) for t in s.split())

def main(cfg_path, W):
    cfg = json.load(open(cfg_path))
    # ---------- audio: hook + body, pausas cortadas, tempo 1.2 ----------
    hook_end = cfg.get('hook_end') or dur(f'{W}/hook.mp3')
    hiv = keep_intervals(0, hook_end, silences(f'{W}/hook.mp3'))
    cut_concat(f'{W}/hook.mp3', hiv, f'{W}/_hook.wav')
    H = dur(f'{W}/_hook.wav') + GAP
    biv = keep_intervals(0, dur(f'{W}/body.mp3'), silences(f'{W}/body.mp3'))
    cut_concat(f'{W}/body.mp3', biv, f'{W}/_body.wav')
    run('-i', f'{W}/_hook.wav', '-i', f'{W}/_body.wav', '-filter_complex',
        f'[0:a]apad=pad_dur={GAP}[h];[h][1:a]concat=n=2:v=0:a=1[o]', '-map', '[o]', '-ar', '48000', f'{W}/_narr.wav')
    SPEECH_END = dur(f'{W}/_narr.wav')
    TOTAL = SPEECH_END + TAIL
    MH, MB = mapper(hiv, 0), mapper(biv, H)
    words = [dict(x, s=MH(x['s']), e=MH(x['e']), hook=True) for x in words_of(f'{W}/hook.mp3') if x['s'] < hook_end]
    words += [dict(x, s=MB(x['s']), e=MB(x['e']), hook=False) for x in words_of(f'{W}/body.mp3')]
    # troca as palavras do Whisper pelas do roteiro (corrige erros de transcrição nas legendas)
    import difflib
    for key, is_hook in (('hook_text', True), ('body_text', False)):
        if not cfg.get(key): continue
        idx = [i for i, x in enumerate(words) if x['hook'] == is_hook]
        script = cfg[key].split()
        a = [norm(words[i]['w']) for i in idx]; b = [norm(t) for t in script]
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            n, m = i2 - i1, j2 - j1
            if op in ('equal', 'replace') and n and m and max(n, m) <= 3 * min(n, m):
                for k in range(n):
                    words[idx[i1 + k]]['w'] = ' '.join(script[j1 + k * m // n: j1 + (k + 1) * m // n])
    json.dump(words, open(f'{W}/_words.json', 'w'), ensure_ascii=False)
    nw = [norm(x['w']) for x in words]
    nw = [t.split()[0] if t else t for t in nw]
    last_sentence = max(i for i, x in enumerate(words) if i == 0 or re.search(r'[.!?…]$', words[i - 1]['w'])) if words else 0
    CTA0 = min(words[-1]['e'] + 0.2, TOTAL - 1.2) if cfg.get('cta_after_speech') else None

    def locate(at, after=0.0):
        if at == '@0': return 0.0
        if at == '@body': return H
        if at == '@cta': return CTA
        if at.startswith('@last:'): return TOTAL - float(at[6:])
        toks = norm(at).split()
        for i in range(len(nw) - len(toks) + 1):
            if words[i]['s'] >= after - 0.01 and nw[i:i + len(toks)] == toks:
                return words[i]['s']
        near = ' '.join(x['w'] for x in words if x['s'] >= after - 0.01)[:300]
        raise SystemExit(f'frase não encontrada na narração: "{at}" (depois de {after:.2f}s). Texto transcrito a partir daí: {near}')

    # CTA aparece na última frase da história (a que tem "comenta"/"parte"), ou nos últimos 2,5 s
    cta_i = next((i for i in range(len(words)) if not words[i]['hook'] and nw[i] in ('comenta', 'comente', 'segue', 'siga')), None)
    CTA = words[cta_i]['s'] if cta_i is not None else TOTAL - 2.5

    # ---------- planos ----------
    shots, t = [], 0.0
    for sh in cfg['shots']:
        st = locate(sh['at'], t)
        shots.append(dict(sh, start=st)); t = st
    shots[0]['start'] = 0.0
    for i, sh in enumerate(shots):
        sh['end'] = shots[i + 1]['start'] if i + 1 < len(shots) else TOTAL
    shots = [s for s in shots if s['end'] - s['start'] > 0.04]

    post = 'scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,unsharp=5:5:0.5,fps=30,format=yuv420p'
    shake = ",scale=1188:2112,crop=1080:1920:x='54+30*sin(t*47)*exp(-1.6*t)':y='96+30*cos(t*53)*exp(-1.6*t)'"
    FR = [(1.0, .5, .5), (1.32, .5, .38), (1.15, .25, .5), (1.45, .5, .55), (1.22, .75, .45)]

    def reframe(src, d, i):
        n = max(2, round(d / 0.8)); L = d / n; outs = []
        for k in range(n):
            z, fx, fy = FR[(k + i) % len(FR)] if k else FR[0]
            w, h = int(1080 / z) // 2 * 2, int(1920 / z) // 2 * 2
            o = f'{W}/_r{i:02d}_{k}.mp4'
            run('-ss', f'{k*L:.3f}', '-t', f'{L:.3f}', '-i', src, '-vf',
                f'crop={w}:{h}:{int((1080-w)*fx)}:{int((1920-h)*fy)},scale=1080:1920:flags=lanczos,fps=30,format=yuv420p',
                '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', o)
            outs.append(o)
        open(f'{W}/_r{i:02d}.txt', 'w').write(''.join(f"file '{o}'\n" for o in outs))
        run('-f', 'concat', '-safe', '0', '-i', f'{W}/_r{i:02d}.txt', '-c', 'copy', f'{W}/_rf{i:02d}.mp4')
        return f'{W}/_rf{i:02d}.mp4'

    parts = []
    for i, s in enumerate(shots):
        d = s['end'] - s['start']; out = f'{W}/_p{i:02d}.mp4'; src = s['src']
        is_still = src.startswith('lastframe:') or src.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
        if not is_still:
            sp = s.get('speed', 'auto')
            if sp == 'auto':  # estica ou acelera o clipe pra caber no plano (0.55–1.4x)
                avail = dur(f'{W}/{src}') - s.get('inp', 0)
                sp = min(1.4, max(0.55, avail / d))
            vf = (f"trim=start={s.get('inp', 0)}:duration={s.get('len', 60)},setpts=(PTS-STARTPTS)/{sp},"
                  f"tpad=stop_mode=clone:stop_duration={d},trim=duration={d},setpts=PTS-STARTPTS,{post}")
            if s.get('shake'): vf += shake + ',format=yuv420p'
            run('-i', f'{W}/{src}', '-vf', vf, '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', out)
        else:
            if src.startswith('lastframe:'):
                png = f'{W}/_lf{i:02d}.png'
                run('-sseof', '-0.1', '-i', f'{W}/{src[10:]}', '-frames:v', '1', '-vf', 'scale=1080:1920:flags=lanczos', png)
                src_path = png
            else:
                src_path = f'{W}/{src}'
            z0, z1 = s.get('zoom', [1.0, 1.15]); fx, fy = s.get('focus', [0.5, 0.5]); n = int(round(d * FPS))
            vf = (f"scale=2160:3840:flags=lanczos,zoompan=z='{z0}+({z1}-{z0})*on/{max(n-1,1)}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d={n}:s=1080x1920:fps={FPS},"
                  "unsharp=5:5:0.4,format=yuv420p")
            if s.get('shake'): vf += shake + ',format=yuv420p'
            if s.get('flare'): vf += ",fade=t=in:st=0:d=0.05:color=white"
            run('-loop', '1', '-i', src_path, '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', out)
        if s['start'] >= H - 0.01 and d > 1.2 and not s.get('flare') and not s.get('noreframe'):
            out = reframe(out, d, i)
        parts.append(out)
    open(f'{W}/_concat.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    run('-f', 'concat', '-safe', '0', '-i', f'{W}/_concat.txt', '-c', 'copy', f'{W}/_picture.mp4')

    # ---------- legendas ----------
    def ts(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
    ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', '', '[V4+ Styles]',
           'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
           'Style: Cap,Noto Sans,64,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,1,0,1,5,2,2,70,70,420,1',
           'Style: Title,Noto Sans,46,&H00FFFFFF,&H00FFFFFF,&H00101010,&H00000000,-1,0,0,0,100,100,2,0,1,3,0,7,70,70,150,1',
           'Style: Hook,Noto Sans,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,2,0,1,8,4,5,50,50,0,1',
           'Style: Big,Noto Sans,170,&H0000D7FF,&H0000D7FF,&H00000000,&H80000000,-1,0,0,0,100,100,2,0,1,12,6,5,40,40,0,1',
           'Style: CTA,Noto Sans,110,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,-1,0,0,0,100,100,2,0,3,10,0,5,60,60,0,1',
           '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    pop = '{\\fscx60\\fscy60\\t(0,110,\\fscx110\\fscy110)\\t(110,200,\\fscx100\\fscy100)}'
    big = [(locate(b['at']), b['text']) for b in cfg.get('hook_big', [])]
    big.sort()
    first_big = big[0][0] if big else H
    hook_words = [x['w'] for x in words if x['hook'] and x['s'] < first_big - 0.01]
    if hook_words:
        txt = ' '.join(hook_words).upper().rstrip(',.!')
        ws = txt.split(); mid = (len(ws) + 1) // 2
        ass.append(f"Dialogue: 3,{ts(0.05)},{ts(first_big)},Hook,,0,0,0,,{{\\pos(540,760)}}{pop}{' '.join(ws[:mid])}\\N{' '.join(ws[mid:])}")
    for j, (a, tx) in enumerate(big):
        b = big[j + 1][0] if j + 1 < len(big) else H
        ass.append(f'Dialogue: 3,{ts(a)},{ts(b)},Big,,0,0,0,,{{\\pos(540,960)}}{pop}{tx}')
    ass.append(f"Dialogue: 0,{ts(H)},{ts(CTA)},Title,,0,0,0,,{cfg['series']}")
    # legendas da história: blocos de 3–5 palavras, quebra em pontuação
    body = [x for x in words if not x['hook'] and x['s'] < CTA - 0.05]
    chunk = []
    def flush(nxt):
        if not chunk: return
        a, b = chunk[0]['s'], min(chunk[-1]['e'] + 0.25, nxt)
        txt = ' '.join(c['w'] for c in chunk if c['w']).upper()
        if not txt: chunk.clear(); return
        ass.append(f"Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\fscx85\\fscy85\\t(0,100,\\fscx100\\fscy100)}}{txt}")
        chunk.clear()
    for k, x in enumerate(body):
        chunk.append(x)
        nxt = body[k + 1]['s'] if k + 1 < len(body) else CTA
        if len(chunk) >= 5 or re.search(r'[.!?…]$', x['w']) or (len(chunk) >= 2 and re.search(r'[,;:]$', x['w'])) or nxt - x['e'] > 0.35:
            flush(nxt)
    flush(CTA)
    ass.append(f"Dialogue: 2,{ts(CTA)},{ts(TOTAL)},CTA,,0,0,0,,{{\\fad(150,0)\\fscx70\\fscy70\\t(0,220,\\fscx100\\fscy100)}}{cfg['cta']}")
    open(f'{W}/_captions.ass', 'w').write('\n'.join(ass) + '\n')

    # ---------- mix ----------
    inputs = ['-i', f'{W}/_narr.wav', '-stream_loop', '-1', '-i', f'{SOUND}/music-pad.wav', '-stream_loop', '-1', '-i', f'{SOUND}/ambience-wind.wav']
    flt = [f'[0:a]apad,atrim=0:{TOTAL:.3f}[v]', f'[1:a]atrim=0:{TOTAL:.3f},volume=0.06[m]', f'[2:a]atrim=0:{TOTAL:.3f},volume=0.05[a]']
    labels, k = ['[v]', '[m]', '[a]'], 3
    for fx in cfg.get('sfx', []):
        tm = locate(fx['at']); ms = int(tm * 1000)
        inputs += ['-i', f"{SOUND}/{fx['file']}"]
        d = f",atrim=0:{fx['duration']},afade=t=out:st={max(0, fx['duration']-0.3)}:d=0.3" if 'duration' in fx else ''
        flt.append(f"[{k}:a]aformat=channel_layouts=stereo{d},volume={fx.get('gain', 0.3)},adelay={ms}|{ms}[s{k}]")
        labels.append(f'[s{k}]'); k += 1
    flt.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,atrim=0:{TOTAL:.3f},alimiter=limit=0.95[mix]')
    run(*inputs, '-filter_complex', ';'.join(flt), '-map', '[mix]', '-ar', '48000', '-c:a', 'pcm_s16le', f'{W}/_mix.wav')
    out = f"{W}/{cfg['out']}.mp4"
    run('-i', f'{W}/_picture.mp4', '-i', f'{W}/_mix.wav', '-vf', f'subtitles={W}/_captions.ass', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '20', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out)
    run('-i', out, '-vf', 'fps=1/3,scale=150:-1,tile=10x3', '-frames:v', '1', f"{W}/{cfg['out']}_sheet.png")
    print(json.dumps({'out': out, 'duration': round(TOTAL, 2), 'hook': round(H, 2), 'shots': len(shots)}))

if __name__ == '__main__':
    main(sys.argv[1], os.path.abspath(sys.argv[2]))
