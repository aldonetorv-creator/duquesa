#!/usr/bin/env bash
# Monta o vídeo da abertura a partir dos PNGs renderizados e salva o quadro final.
#   ./gerar-video.sh abertura-3 b_frames 60    # logo Brilhante (brilhante.py)
#   ./gerar-video.sh abertura-2 frames 30      # ícone antigo (intro.py)
# Use um NOME NOVO a cada versão (abertura-4, abertura-5...): o celular guarda /media por 7 dias.
# Depois troque os dois nomes em public/index.html (procure por "abertura-").
set -e
cd "$(dirname "$0")"
NOME=${1:-abertura-3}; PASTA=${2:-b_frames}; FPS=${3:-60}
FF=${FFMPEG:-ffmpeg}; PY=${PYTHON:-python3}
DEST=${DEST:-../../public/media}
"$FF" -loglevel error -y -framerate "$FPS" -i "saida/$PASTA/%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset slow -tune animation -crf "${CRF:-19}" -aq-mode 3 -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -movflags +faststart -an "$DEST/$NOME.mp4"
ULT=$(ls "saida/$PASTA"/*.png | tail -1)
"$PY" -c "import sys; from PIL import Image; Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2], quality=90, method=6)" "$ULT" "$DEST/$NOME.webp"
ls -la "$DEST"
