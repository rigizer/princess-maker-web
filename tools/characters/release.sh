#!/bin/sh
# release.sh [스타일 ...]   지정한 스타일만, 없으면 모두 build/<스타일>/<스타일>.glb와 .json으로 만든다.
# PYTHON과 CHROMIUM에 실행 파일의 경로를 지정할 수 있다.
set -e
S=$(cd "$(dirname "$0")" && pwd)
PY=${PYTHON:-python3}
B=$S/build
export PYTHONDONTWRITEBYTECODE=1

step() { # 폴더, 스크립트, 인자
  d=$1; shift
  echo "== $STYLE $d: $1"
  L=$O/log_$(basename "$d").txt
  (cd "$T/$d" && "$PY" "$@") > "$L" 2>&1 || { tail -25 "$L"; exit 1; }
  if grep -q '^Traceback' "$L"; then tail -25 "$L"; exit 1; fi
}

[ $# -gt 0 ] && [ "$1" != all ] || set -- princess gothic elf sailor idol shrine
for n in "$@"; do [ -d "$S/styles/$n" ] || { echo "styles/$n 폴더가 없습니다"; exit 1; }; done

for STYLE in "$@"; do
  export STYLE
  O=$B/$STYLE; T=$O/src; D=$S/styles/$STYLE
  # 공통 소스 위에 스타일의 파일을 겹친다. 겹치기 전의 공통 파일은 base에 남는다.
  rm -rf "$T"; mkdir -p "$T/style" "$T/base"
  cp -R "$S/shared/." "$T/"
  cp -R "$S/shared/hair" "$S/shared/outfit" "$T/base/"
  cp -R "$D/hair" "$D/outfit" "$T/"
  for f in design.py pose.py; do [ ! -e "$D/$f" ] || cp "$D/$f" "$T/style/"; done
  mkdir -p "$T/build" "$T/face/work" "$T/hair/tex" "$T/hair/work" "$T/outfit/tex" "$T/outfit/work"

  step body/hands build_hands.py
  step body build_body.py
  step body figure.py
  step body export_poses.py
  step outfit paint.py
  step outfit build.py
  step hair paint.py
  step hair build_hair.py # 머리는 완성된 옷을 피해 놓이므로 옷 다음이다
  step face build_face.py
  step assemble assemble.py --out="$O/$STYLE"
  ls -l "$O/$STYLE.glb" "$O/$STYLE.json"
done
