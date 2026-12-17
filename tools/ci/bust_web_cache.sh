#!/usr/bin/env bash
# Gives the web build's game files names that change with every commit (index-<commit>.pck/.wasm/...),
# so a browser never runs a cached old copy after an update (run by web.yml after the export).
set -euo pipefail
dir="${1:-build/web}"
tag="index-$(git rev-parse --short HEAD)"
for ext in pck wasm audio.worklet.js audio.position.worklet.js; do
  if [ -f "$dir/index.$ext" ]; then cp "$dir/index.$ext" "$dir/$tag.$ext"; fi
done
grep -q '"executable":"index"' "$dir/index.html"
sed -i -e "s/\"executable\":\"index\"/\"executable\":\"$tag\"/" \
  -e "s/\"index\.pck\":/\"$tag.pck\":/" -e "s/\"index\.wasm\":/\"$tag.wasm\":/" \
  -e "s/src=\"index\.js\"/src=\"index.js?v=$tag\"/" "$dir/index.html"
grep -q "\"executable\":\"$tag\"" "$dir/index.html"
echo "Web files tagged $tag"
