#!/usr/bin/env bash
# Safe @gltf-transform/cli wrapper for Three.js GLBs.
# Modes:
#   procedural  -> meshopt directly (preserves TEXCOORD_0 & COLOR_0 when no textures embedded)
#   textured    -> optimize with WebP 1K + meshopt + --palette false (preserves material names)
#
# Usage:
#   ./optimize-glb.sh procedural input_raw.glb output.glb
#   ./optimize-glb.sh textured input.gltf output.glb [texture-size]
set -euo pipefail

if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <procedural|textured> <input> <output.glb> [texture-size=1024]"
  exit 1
fi

MODE="$1"
INPUT="$2"
OUTPUT="$3"
TEX_SIZE="${4:-1024}"
export npm_config_registry="${npm_config_registry:-https://registry.npmjs.org/}"

mkdir -p "$(dirname "$OUTPUT")"

case "$MODE" in
  procedural)
    npx --yes @gltf-transform/cli meshopt "$INPUT" "$OUTPUT"
    ;;
  textured)
    npx --yes @gltf-transform/cli optimize "$INPUT" "$OUTPUT" \
      --compress meshopt \
      --texture-compress webp \
      --texture-size "$TEX_SIZE" \
      --palette false
    ;;
  *)
    echo "Unknown mode '$MODE' (expected: procedural | textured)"
    exit 1
    ;;
esac

echo "Saved: $OUTPUT ($(du -h "$OUTPUT" | cut -f1))"
npx --yes @gltf-transform/cli inspect "$OUTPUT" | head -n 30
