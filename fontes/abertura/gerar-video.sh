#!/usr/bin/env bash
# Monta o vídeo da abertura a partir de saida/frames/ (180 PNGs de 960 px) e salva o quadro final.
# Use um NOME NOVO a cada versão (abertura-3, abertura-4...): o celular guarda /media por 7 dias.
# Depois troque os dois nomes em public/index.html (procure por "abertura-").
set -e
cd "$(dirname "$0")"
NOME=${1:-abertura-3}
DEST=../../public/media
ffmpeg -loglevel error -y -framerate 30 -i saida/frames/%04d.png -c:v libx264 -preset slow -crf 19 \
  -pix_fmt yuv420p -profile:v high -movflags +faststart -an "$DEST/$NOME.mp4"
python3 -c "from PIL import Image; Image.open('saida/frames/0180.png').convert('RGB').save('$DEST/$NOME.webp', quality=88, method=6)"
ls -la "$DEST"
