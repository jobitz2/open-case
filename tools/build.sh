#!/bin/sh
# Rebuilds model/pc.glb and model/laptop.glb. Needs Blender 5 and Node.
set -e
cd "$(dirname "$0")/.."
for name in pc laptop; do
  blender -b --factory-startup -P "tools/build_$name.py" -- "$PWD" 2>&1 | grep -E "KINDS|Error|line " || true
  npx --yes gltfpack@1.3.0 -i "model/build/$name.glb" -o "model/$name.glb" -cc -kn -km -ke -vp 15
done
