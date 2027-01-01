#!/bin/sh
# Rebuilds build/princess.glb and build/princess.json. PYTHON and CHROMIUM may be set.
set -e
V=$(cd "$(dirname "$0")" && pwd); PY=${PYTHON:-python3}; L=$(mktemp); trap 'rm -f "$L"' EXIT
step(){ d=$1; shift; echo "== $d: $1"; (cd "$V/$d" && "$PY" "$@" > "$L" 2>&1) || { tail -15 "$L"; exit 1; }; if grep -q "^Traceback" "$L"; then tail -15 "$L"; exit 1; fi; }
mkdir -p "$V/build" "$V/face/work" "$V/hair/tex" "$V/outfit/tex" "$V/outfit/work"
step hands build_hands.py
step body build_body.py
step body export_poses.py
step hair paint.py tex          # the outfit's atlas uses the ribbon, and the hair's bow uses the outfit's atlas
step outfit paint.py
step outfit build.py
step hair build_hair.py
step face build_face.py
step body assemble.py --out="$V/build/princess"
ls -l "$V/build/princess.glb" "$V/build/princess.json"
