# 3rd Grade Math Games: criativo v1 (EUA, inglês)

**Vídeo final:** `video/v1/criativo_3rd_grade_math_v1.mp4` (1080×1920, 30 fps, H.264 yuv420p, faststart, 13,0 s)

## Roteiro (narração em inglês)
> Mom, your third grader can master math just by playing, away from screens. These math games are ready to go: just print and play at home. Over one hundred games for one tiny price. Tap the link and grab yours now.

- Frase fixa do topo: **3RD GRADE MATH GAMES** (branco) / **READY TO PRINT & PLAY** (amarelo)
- Card final: selo **ONLY / $9.90 / one-time payment**, botão **GET INSTANT ACCESS**
- Quantidade: "over one hundred" na fala = selo "100+ GAMES" na capa e nos mockups

## Pastas
| Pasta | Conteúdo |
|---|---|
| `entregavel/` | PDF de amostra (10 páginas: capa + 9 jogos) + PNGs das páginas + `respostas.json` |
| `mockups/` | capa 3D com folhas em leque, tablet + celular, hero (combinado), selo 100+ (PNG com transparência) |
| `gravacoes/` | gravações próprias: `pdf_rolagem.mp4`, `mockup_hero.mp4`, `cena_*.mp4` |
| `clips_tiktok/` | vazia: coloque aqui os clipes minerados (veja abaixo) |
| `video/v1/` | roteiro, narração (original e cortada), `palavras.json`, música/efeitos, mix, `cenas.json`, prancha de teste, vídeo final |
| `scripts/` | tudo o que gera os arquivos acima |
| `fontes/` | Fredoka, Nunito, Baloo 2, Gochi Hand, Patrick Hand (licença OFL) |

## Clipes usados (ordem no vídeo)
| Início | Trecho da fala | Clipe | Origem |
|---|---|---|---|
| 0,00 s | Mom, your third grader can master math | `gravacoes/cena_atividade.mp4` | próprio: lápis escrevendo as respostas na página "Division Pizza Party" |
| 2,21 s | just by playing | `gravacoes/cena_pintando.mp4` | próprio: giz de cera pintando a página "Fraction Coloring Fun" |
| 3,21 s | away from screens | `gravacoes/cena_jogo.mp4` | próprio: dado rolando e peão andando no "Times Table Race" |
| 4,26 s | These math games are ready to go | `gravacoes/pdf_rolagem.mp4` | próprio: PDF rolando, 0,45 s por página |
| 5,91 s | just print | `gravacoes/cena_impressora.mp4` | próprio: impressora (ilustração) soltando as páginas reais |
| 6,52 s | and play at home | `gravacoes/cena_cartas.mp4` | próprio: cartas do "Multiplication War" sendo distribuídas na mesa |
| 7,33 s | Over one hundred games for one tiny | `gravacoes/mockup_hero.mp4` | próprio: mockup com zoom lento |
| 9,16 s | price. Tap the link and grab yours now. | card final (CTA) | gerado na montagem |

Nenhum clipe veio do TikTok: a rede deste ambiente bloqueia o TikTok.

## Trocar por clipes do TikTok (no seu computador)
Termos de busca no TikTok (EUA):
- "kid doing math worksheet at table"
- "child coloring worksheet"
- "kids playing outside no screens"
- "printing worksheets for kids" / "printer printing pages"
- "homeschool math game" / "math card game kids"

```
yt-dlp -f "bv*[height<=1920]+ba/b" -o "criativos/clips_tiktok/%(id)s.%(ext)s" "URL_DO_TIKTOK"
ffmpeg -i criativos/clips_tiktok/ID.mp4 -vf "fps=0.5,scale=216:384,tile=8x1" tira_ID.png
```
Depois, em `video/v1/cenas.json`, troque `arquivo` e `ss` da cena e rode a montagem (comandos abaixo).
Atenção: usar vídeo de terceiros em anúncio pago exige autorização do criador.

## Como regerar
```
python3 scripts/entregavel.py          # páginas + PDF
python3 scripts/mockups.py             # mockups
python3 scripts/cenas.py               # gravações (ou: python3 scripts/cenas.py cena_jogo)
python3 scripts/audio_synth.py 14      # música + whoosh + cha-ching
python3 scripts/montagem.py v1 --quadros 0.5,2.6,3.8,5.0,6.3,6.9,8.0,9.8,12.2   # prancha de teste
python3 scripts/montagem.py v1         # vídeo final (vídeo + mixagem + mux)
```
Para mudar o preço, o texto do botão ou a frase do topo, edite `video/v1/cenas.json` e rode só a montagem.

## Áudio
- Voz: Kokoro TTS, voz `af_heart` (Apache-2.0), gerada localmente.
- Silêncios cortados com limiar de -42 dB (cortes > 0,14 s, mantendo 0,07 s de respiro): 12,99 s → 11,51 s.
- Tempo de cada palavra: alinhamento forçado com o pocketsphinx (os pesos do Whisper não puderam ser baixados neste ambiente). O reconhecimento livre da voz bateu 100% com o roteiro.
- Voz em -16,0 LUFS (pico -1,5 dBTP); música ~18 dB abaixo, com ducking, fade-in e fade-out; whoosh em cada corte; cha-ching na entrada do selo de preço. Mix final em -15,8 LUFS, pico -3,8 dB.
- Música e efeitos sintetizados do zero (`scripts/audio_synth.py`): sem direitos de terceiros.
