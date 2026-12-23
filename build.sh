#!/bin/sh
# Собирает index.html из модулей в src/ (models.html — модели из Blender: tools/addmodel.py)
set -eu
cd "$(dirname "$0")"
test -s src/models.html
test -s src/archive.jpg
tmp=$(mktemp ./index.html.XXXXXX)
trap 'rm -f "$tmp"' EXIT
{
  sed '/^<script>$/,$d' src/head.html
  cat src/models.html
  printf '<img hidden id="archive-sheet" alt="" src="data:image/jpeg;base64,'
  base64 < src/archive.jpg | tr -d '\n'
  echo '">'
  echo '<script>'
  cat src/1-engine.js src/2-world.js src/3-game.js src/3b-anim.js src/4-puzzles.js src/5-story.js src/5b-district.js src/5c-act2.js src/5d-act3.js src/5e-fx.js src/5f-act4.js src/5g-city.js src/5h-act5.js src/5i-tide.js src/5j-last.js src/5k-menu.js src/6-scenes.js
} > "$tmp"
chmod 644 "$tmp"
mv "$tmp" index.html
echo "index.html собран ($(wc -c < index.html) байт)"
