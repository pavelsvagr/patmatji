#!/bin/bash
# Otevře obrázek a na macOS ho zkopíruje do schránky. Použití: show.sh /abs/cesta/meme.jpg
set -e
f="$1"
[ -f "$f" ] || { echo "Soubor neexistuje: $f" >&2; exit 1; }
case "$(uname)" in
  Darwin)
    case "$f" in
      *.png) cls="«class PNGf»" ;;
      *.gif) cls="GIF picture" ;;
      *) cls="JPEG picture" ;;
    esac
    osascript -e "set the clipboard to (read (POSIX file \"$f\") as $cls)" 2>/dev/null \
      && echo "Zkopírováno do schránky." || echo "Do schránky se zkopírovat nepodařilo."
    open "$f"
    ;;
  Linux)
    command -v xdg-open >/dev/null && xdg-open "$f" >/dev/null 2>&1 &
    ;;
esac
echo "$f"
