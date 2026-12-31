# Criativos — Gerador de Etiquetas Escolares

Produto: gerador de etiquetas escolares pelo celular, R$10 (pagamento único). Narração em `gravacoes/narracao.mp3`.
Material da cliente: `gravacoes/produto_1..4.mp4` (vídeos do produto) e `pdf/etiquetas-{lucas,maria,pedro}.pdf` (folhas; páginas em `pdf_paginas/`).
Cenas animadas em `scripts/graficos.py` (`g_leque`, `g_folha_lucas`, `g_digitando`) e mockup do cartão (`--hero`, `mockups/mockup_hero.png`).

## v1 — prévia `video/v1/previa_etiquetas_v1.mp4`
1080×1920, 27,7 s, -16 LUFS. Abertura "MÃE, O DINHEIRO ACABA / ANTES DO MÊS?", topo "ETIQUETAS ESCOLARES / FAÇA E VENDA DE CASA", selo "SÓ R$10", botão "TESTE AGORA".

```bash
cd criativos_etiquetas
pdftoppm -r 110 -jpeg pdf/etiquetas-lucas.pdf pdf_paginas/lucas   # idem maria / pedro
python3 scripts/cut_silence.py video/v1/narracao_original.wav video/v1/narracao_cortada.wav
python3 scripts/transcrever.py video/v1/narracao_cortada.wav video/v1/palavras_whisper.json
python3 scripts/graficos.py --hero && python3 scripts/graficos.py
python3 scripts/audio_synth.py 30 v1
python3 scripts/montagem.py v1
```

## v2 — prévia `video/v2/previa_etiquetas_v2.mp4`
Igual à v1, trocando a tela simulada (`g_digitando`) e o leque pelas gravações reais: `gravacoes/gerador_computador.mov` (site do gerador, no notebook: `g_pc_nome`, `g_pc_tema`, `g_pc_pdf`), `gravacoes/gerador_whatsapp.mp4` (celular, em tela cheia: `gerador_whatsapp_tela_cheia.mp4`) e `gravacoes/produto_5.mp4` (folhas nas mãos). `scripts/gerador_real.py` gera essas cenas e corta a barra do navegador (endereço e caminho do arquivo).
```bash
python3 scripts/gerador_real.py
python3 scripts/montagem.py v2
```

## v3 — `video/v3/criativo_etiquetas_v3.mp4` (26,2 s, -16 LUFS; prévia `previa_15s_etiquetas_v3.mp4`)
Narração nova (`gravacoes/narracao_v3.mp3`). Abertura diferente da v2: folhas nas mãos (`produto_5.mp4`) com "FOLHA DE ETIQUETAS / PRONTA COM NOME E TEMA"; topo "GERADOR DE ETIQUETAS / FOLHA PRONTA POR R$10". Cena nova `g_dificil` (folha em branco recebendo uma etiqueta de cada vez). Sem o som de caixa registradora no preço (`"sem_chaching": true` no `cenas.json`).
```bash
python3 scripts/graficos.py dificil
python3 scripts/audio_synth.py 28 v3
python3 scripts/montagem.py v3 --ate 15   # prévia
python3 scripts/montagem.py v3            # final
```

## v4 — `video/v4/criativo_etiquetas_v4.mp4` (27,7 s, -16 LUFS; prévia `previa_15s_etiquetas_v4.mp4`)
Narração `gravacoes/narracao_v4.mp3` (papelaria). Abertura: folha rosa saindo da impressora (`produto_3.mp4`) com "VOCÊ AMA PAPELARIA? / ESSE VÍDEO É PRA VOCÊ"; topo "GERADOR DE ETIQUETAS / FAÇA ATÉ PELO CELULAR". Cena nova `g_pc_galeria` (temas trocando no notebook). No trecho do Canva entra `produto_2.mp4` (folha do Pedro no celular); a cena `g_dificil_canva` foi tirada a pedido. Sem som de caixa registradora.
```bash
python3 scripts/gerador_real.py pc_galeria
python3 scripts/graficos.py dificil_canva
python3 scripts/audio_synth.py 29 v4
python3 scripts/montagem.py v4 --ate 15   # prévia
python3 scripts/montagem.py v4            # final
```

## v5 — `video/v5/criativo_etiquetas_v5.mp4` (29,1 s, -16 LUFS; prévia `previa_15s_etiquetas_v5.mp4`)
Narração `gravacoes/narracao_v5.mp3` (volta às aulas). Abertura: celular com a folha do Pedro (`produto_2.mp4`) e "PRIMEIRO DIA DE AULA / TUDO COM O NOME DELA"; topo "GERADOR DE ETIQUETAS / SEM CANVA, POR R$10". Sem som de caixa registradora.
```bash
python3 scripts/audio_synth.py 30 v5
python3 scripts/montagem.py v5 --ate 15   # prévia
python3 scripts/montagem.py v5            # final
```

## v6 — `video/v6/criativo_etiquetas_v6.mp4` (29,7 s, -16 LUFS; prévia `previa_15s_etiquetas_v6.mp4`)
Narração `gravacoes/narracao_v6.mp3` (renda extra na volta às aulas). Abertura: folha rosa nas mãos (`produto_4.mp4`) com "IDEIA DE RENDA EXTRA / NA VOLTA ÀS AULAS"; topo "GERADOR DE ETIQUETAS / SEM SABER DESENHAR". Sem som de caixa registradora.
```bash
python3 scripts/audio_synth.py 30 v6
python3 scripts/montagem.py v6 --ate 15   # prévia
python3 scripts/montagem.py v6            # final
```

## v7 — `video/v7/criativo_etiquetas_v7.mp4` (30,2 s, -16 LUFS; prévia `previa_15s_etiquetas_v7.mp4`)
Narração `gravacoes/narracao_v7.mp3` (para quem já vende etiqueta). Abertura: gerador no celular em tela cheia, escolhendo o estilo da letra (`gerador_whatsapp_tela_cheia.mp4` a partir de 5,5 s) e "VOCÊ JÁ VENDE / ETIQUETA ESCOLAR?"; topo "GERADOR DE ETIQUETAS / SEM CANVA ATÉ TARDE". Sem som de caixa registradora. Whisper corrigido: "vem de"→"vende", "nem sagem"→"mensagem", "peça"→"pressa".
```bash
python3 scripts/audio_synth.py 30 v7
python3 scripts/montagem.py v7 --ate 15   # prévia
python3 scripts/montagem.py v7            # final
```
