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
