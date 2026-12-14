# Criativos — Pequenos Anatomistas

Página: https://aprimorione.com.br/pequenos-anatomistas · R$ 27 · narração "Roberta" (ElevenLabs) em `gravacoes/narracao_roberta.mp3`.

## v2 (aprovada) — `video/v2/criativo_pequenos_anatomistas_v2.mp4`
1080×1920, 43,7 s, -16 LUFS. Prévia aprovada: `video/v2/previa_21s_pequenos_anatomistas_v2.mp4`.

Clipes do TikTok (só mãos, sem rostos):

| # | Arquivo | Conteúdo | Link |
|---|---|---|---|
| t1 | `clips_tiktok/t1_atividade.criativ_7378584654326107398.mp4` | criança montando corpo de papelão (órgãos) | https://www.tiktok.com/@atividade.criativ/video/7378584654326107398 |
| t2 | `clips_tiktok/t2_anatomy.with.me_7715135496850001166.mp4` | cérebro pintado com lápis de cor | https://www.tiktok.com/@anatomy.with.me/video/7715135496850001166 |
| t3 | `clips_tiktok/t3_anatomy.with.me_7612449405584690446.mp4` | sistema muscular sendo colorido | https://www.tiktok.com/@anatomy.with.me/video/7612449405584690446 |
| t4 | `clips_tiktok/t4_anatomy.with.me_7719249999288356109.mp4` | crânio sendo colorido | https://www.tiktok.com/@anatomy.with.me/video/7719249999288356109 |
| t5 | `clips_tiktok/t5_lorenavalitutti_7351049113384832289.mp4` | coração anatômico à caneta | https://www.tiktok.com/@lorenavalitutti/video/7351049113384832289 |
| t6 | `clips_tiktok/t6_habibdrawingschool_7664253547487333640.mp4` | coração desenhado à mão | https://www.tiktok.com/@habibdrawingschool/video/7664253547487333640 |

Cenas animadas com as folhas dos PDFs (`pdf_paginas/`, geradas por `scripts/graficos.py` em `gravacoes/g_*.mp4`): capa, grade das 45 atividades, folha "Vamos completar", **folha do coração sendo pintada** (`g_colorindo_coracao`, máscara em `mockups/coracao_mascara.png`), tela da plataforma com barra de progresso, leque dos flashcards e da coleção para colorir. Cartão final: kit da página (`mockups/mockup_hero.png`), selo "SÓ R$27", botão "SAIBA MAIS".

## v1 (substituída) — clipes genéricos de colorir, em `clips_tiktok/v1_descartados/`.

## Regerar
```bash
cd criativos_anatomistas
pdftoppm -r 110 -jpeg <livro.pdf> pdf_paginas/livro      # idem bonus1 / bonus2
python3 scripts/cut_silence.py video/v2/narracao_original.wav video/v2/narracao_cortada.wav
python3 scripts/transcrever.py video/v2/narracao_cortada.wav video/v2/palavras_whisper.json   # palavras.json = mesma, com "R$27," juntado
python3 scripts/graficos.py                 # cenas animadas
python3 scripts/audio_synth.py 45 v2        # música e efeitos
python3 scripts/montagem.py v2 --ate 21     # prévia
python3 scripts/montagem.py v2              # vídeo final
```
