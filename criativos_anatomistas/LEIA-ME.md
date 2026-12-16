# Criativos — Pequenos Anatomistas

Página: https://aprimorione.com.br/pequenos-anatomistas · R$ 27 · narração "Roberta" (ElevenLabs) em `gravacoes/narracao_roberta.mp3`.

## Imagens (`imagens/`)
- `criativo_estatico_ferias_r9_90.webp`: criativo estático "Mãe, chegaram as férias escolares!", R$9,90.
- `mockup_kit_novo.webp`: imagem nova do kit, usada no card final da v6 à v9.

## v9 — `video/v9/criativo_pequenos_anatomistas_v9.mp4`
Mesmo visual da v5 com narração "Raquel" nova (`gravacoes/narracao_raquel6.mp3`), preço **R$9,90** e cartão com a imagem nova do kit. O áudio tem "com **um** lápis de cor" (uma palavra a mais), então os índices das cenas da v5 a partir da palavra 32 foram somados em 1. Abertura do Flow desacelerada para 0,79× (`clips_flow/flow_colorindo_juntas_lento079.mp4`). Cartão final na palavra 100 ("R$9,90.").
```bash
ffmpeg -i clips_flow/flow_colorindo_juntas.mp4 -an -vf "setpts=PTS/0.79,fps=30" -c:v libx264 -crf 16 clips_flow/flow_colorindo_juntas_lento079.mp4
python3 scripts/audio_synth.py 39 v9
python3 scripts/montagem.py v9 --ate 33   # prévia
python3 scripts/montagem.py v9            # final
```

## v8 — `video/v8/criativo_pequenos_anatomistas_v8.mp4`
Mesmo visual da v4 com narração "Raquel" nova (`gravacoes/narracao_raquel5.mp3`), preço **R$9,90** e cartão com a imagem nova do kit (`"hero": "mockup_hero_v7.png"`). Sem a parte dos bônus: cenas da v4 até a palavra 87, cartão final na palavra 88 ("9 reais e 90 centavos" → legenda "R$9,90."). Legenda corrigida: "Marco"→"marca", "Padamento"→"Pagamento".
```bash
python3 scripts/audio_synth.py 36 v8
python3 scripts/montagem.py v8 --ate 31   # prévia
python3 scripts/montagem.py v8            # final
```

## v7 — `video/v7/criativo_pequenos_anatomistas_v7.mp4`
Mesmo visual da v3 com narração "Raquel" nova (`gravacoes/narracao_raquel4.mp3`) e preço **R$9,90**. Sem a parte dos bônus: cenas da v3 até a palavra 73, cartão final na palavra 74 ("Tudo"). Cartão com a imagem nova do kit (`mockups/mockup_hero_v7.png`, original em `mockups/kit_pequenos_anatomistas_novo.webp`), escolhida pela chave `"hero"` no `cenas.json`.
```bash
python3 scripts/audio_synth.py 38 v7
python3 scripts/montagem.py v7 --ate 32   # prévia
python3 scripts/montagem.py v7            # final
```

## v6 — `video/v6/criativo_pequenos_anatomistas_v6.mp4`
1080×1920, 39,7 s, -16 LUFS. Mesmo visual da v2 com narração "Raquel" nova (`gravacoes/narracao_raquel3.mp3`) e preço **R$9,90** (topo, selo e legenda). Cartão com a imagem nova do kit (`"hero": "mockup_hero_v7.png"`). Áudio sem a parte dos bônus: cenas da v2 até a palavra 86, cartão final na palavra 87 ("Tudo").
```bash
python3 scripts/audio_synth.py 42 v6
python3 scripts/montagem.py v6 --ate 33   # prévia
python3 scripts/montagem.py v6            # final
```

## v5 — `video/v5/criativo_pequenos_anatomistas_v5.mp4`
1080×1920, 35,8 s, -16 LUFS. Narração "Raquel" (mãe que trabalha fora, 15 min por dia) em `gravacoes/narracao_raquel2.mp3`.
Abertura "MÃE QUE TRABALHA FORA, / FAÇA ISSO 15 MIN POR DIA" sobre vídeo gerado no Google Flow (`clips_flow/flow_colorindo_juntas.mp4`, desacelerado para 0,85× em `_lento.mp4`); "eu imprimo uma folha" usa `clips_flow/flow_impressora.mp4`. Topo: "15 MINUTOS POR DIA / 45 ATIVIDADES POR R$27". Cartão final na palavra 99 ("27").
Clipes novos do TikTok em `clips_tiktok/v5/`: rins sendo coloridos — https://www.tiktok.com/@anatomy.with.me/video/7689917007973698830. Também usa t6 (coração), t1 (corpo de papelão) e as cenas `g_*` já existentes.
```bash
ffmpeg -i clips_flow/flow_colorindo_juntas.mp4 -an -vf "setpts=PTS/0.85,fps=30" -c:v libx264 -crf 16 clips_flow/flow_colorindo_juntas_lento.mp4
python3 scripts/audio_synth.py 40 v5
python3 scripts/montagem.py v5 --ate 20   # prévia
python3 scripts/montagem.py v5            # final
```

## v4 — `video/v4/criativo_pequenos_anatomistas_v4.mp4`
1080×1920, 38,5 s, -16 LUFS. Narração "Raquel" em `gravacoes/narracao_raquel.mp3`.
Abertura "MÃE, NÃO ERRE NESSAS FÉRIAS / TIRE ELE DO CELULAR ASSIM" sobre os clipes t2 (cérebro com lápis de cor) e t3 (músculos), diferentes da v3. Reaproveita as cenas da v3 + `g_colorindo_coracao`, `g_folha_completar`, `g_colecao` (+36 páginas). Cartão final na palavra 100 ("R$27,").
```bash
python3 scripts/audio_synth.py 42 v4
python3 scripts/montagem.py v4 --ate 22   # prévia
python3 scripts/montagem.py v4            # final
```

## v3 (aprovada) — `video/v3/criativo_pequenos_anatomistas_v3.mp4`
1080×1920, 45,5 s, -16 LUFS. Narração "Bea" (férias escolares) em `gravacoes/narracao_bea.mp3`. Prévia aprovada: `video/v3/previa_26s_pequenos_anatomistas_v3.mp4`.
Frase de abertura "AS FÉRIAS ESTÃO CHEGANDO / E AGORA, MÃE?", depois "DIVERSÃO NAS FÉRIAS / 45 ATIVIDADES POR R$27". Cartão final na palavra 90 ("Tudo").

Clipes do TikTok (`clips_tiktok/v3/`, só mãos):

| # | Conteúdo | Link |
|---|---|---|
| a | esqueleto de mão carimbada + coração rosa | https://www.tiktok.com/@home_is_where_the_art_is/video/7281343261665447201 |
| b | atividade de anatomia com criança | https://www.tiktok.com/@the.littles.learn/video/7275201072128462082 |
| c | raio-x da mão | https://www.tiktok.com/@pitscoed/video/7294021290581642539 |
| e | pulmões desenhados | https://www.tiktok.com/@habibdrawingschool/video/7590036934320229640 |

Gravações da plataforma (filmadas da tela pela cliente): `gravacoes/plataforma_pc_1.mp4` e `plataforma_pc_2.mp4`. `scripts/plataforma_real.py` recorta a tela, clareia e põe em moldura de notebook/celular (`g_pc_inicio`, `g_pc_atividades`, `g_pc_pulmoes`, `g_pc_desenhar`, `g_cel_progresso`). Gravação direta de tela (Win+G / gravador do celular) deixaria mais nítido.
Cenas das folhas: `capa_ferias`, `grade_ferias`, `colorindo_cerebro` (livro-27, `mockups/cerebro_mascara.png`), `imprimir`, `flashcards2`, `colecao2`.

```bash
python3 scripts/plataforma_real.py
python3 scripts/graficos.py capa_ferias grade_ferias colorindo_cerebro imprimir flashcards2 colecao2
python3 scripts/montagem.py v3 --ate 26   # prévia
python3 scripts/montagem.py v3            # final
```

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
