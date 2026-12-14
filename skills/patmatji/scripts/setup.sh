#!/bin/bash
# Stáhne data pro /patmatji do ~/.patmatji (nebo $PATMATJI_HOME). Trvá asi 15 minut, zabere asi 250 MB.
set -e
cd "$(dirname "$0")"
command -v uv >/dev/null || { echo "Chybí uv: https://docs.astral.sh/uv/" >&2; exit 1; }
echo "1/3 Šablony ze seriálu"
uv run -q extract_frames.py --from-templates
echo "2/3 Memes z Redditu"
python3 scrape_reddit.py
echo "3/3 Přepis textu"
if [ "$(uname)" = Darwin ]; then
  uv run -q ocr_index.py
else
  echo "OCR běží jen na macOS. Bez něj funguje jen výroba nových memes." >&2
fi
echo "Hotovo."
