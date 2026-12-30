#!/bin/bash
# Build solid.min.js (Three.js + solid.src.js in one file). Only needed after changing solid.src.js or the version below; the result is in git.
#   bash studio/tools/three/build.sh
set -euo pipefail
source "$(dirname "$0")/../../env.sh"
THREE=0.188.0; ESBUILD=0.25.12; SUM="GaivmqgAanchd5Jcw3qV2BY6HwWjkJsYDIuG7MHFNAiVFqrJJjgUtZR+wfCNNIfoWb7pFGcI5nywzfeyvCamYg=="      # sha512 from registry.npmjs.org
D="$STUDIO/tools/three"; C="$RETOOK_HOME/cache/three-$THREE"
if [ ! -s "$C/node_modules/three/package.json" ]; then
  mkdir -p "$C/node_modules"; curl -fsSL --retry 3 -o "$C/three.tgz" "https://registry.npmjs.org/three/-/three-$THREE.tgz"
  [ "$(openssl dgst -sha512 -binary "$C/three.tgz" | base64 | tr -d '\n')" = "$SUM" ] || { rm -f "$C/three.tgz"; echo "STOP: Three.js did not download correctly" >&2; exit 1; }
  tar xzf "$C/three.tgz" -C "$C/node_modules"; rm -rf "$C/node_modules/three"; mv "$C/node_modules/package" "$C/node_modules/three"; rm -f "$C/three.tgz"
fi
cp "$D/solid.src.js" "$C/solid.src.js"
(cd "$C" && npx --yes "esbuild@$ESBUILD" solid.src.js --bundle --minify --format=iife --target=chrome120 --legal-comments=none --banner:js="/* Three.js $THREE, MIT licence, (c) 2010-2026 three.js authors: LICENSE-three.txt. Built from solid.src.js by build.sh */" --outfile="$D/solid.min.js")
cp "$C/node_modules/three/LICENSE" "$D/LICENSE-three.txt"; ls -l "$D/solid.min.js"
