#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT"

if [ "${CHECK_IN_CONTAINER:-0}" != "1" ]; then
  if [ -r /etc/os-release ]; then
    # shellcheck disable=SC1091
    . /etc/os-release
  fi
  if [ "${ID:-}" = "debian" ] && [ "${VERSION_CODENAME:-}" = "trixie" ]; then
    CHECK_IN_CONTAINER=1
  else
    command -v docker >/dev/null
    docker run --rm \
      -e CHECK_IN_CONTAINER=1 \
      -v "$ROOT:/work" \
      -w /work \
      debian:trixie \
      bash /work/tools/check.sh
    exit
  fi
fi

export DEBIAN_FRONTEND=noninteractive
export LANG=C.UTF-8
export LC_ALL=C.UTF-8

apt-get update
apt-get install -y ca-certificates git
git config --global --add safe.directory /work

if [ -f /etc/apt/sources.list.d/debian.sources ]; then
  sed -i "s/^Types: deb$/Types: deb deb-src/" /etc/apt/sources.list.d/debian.sources
else
  cat >> /etc/apt/sources.list <<'EOF'
deb-src http://deb.debian.org/debian trixie main contrib non-free non-free-firmware
deb-src http://deb.debian.org/debian trixie-updates main contrib non-free non-free-firmware
EOF
fi

apt-get update
apt-get build-dep -y kwin
apt-get install -y \
  kwin-dev extra-cmake-modules build-essential cmake ninja-build pkg-config \
  wayland-protocols glslang-tools python3 libxml2-utils qt6-declarative-dev-tools \
  python3-moderngl python3-pyqt6 libgl1 libegl1

bash -n build.sh config/hooks/normal/050-vibed-install.hook.chroot
find custom -name '*.py' -print0 | xargs -0 -n1 python3 -m py_compile
python3 tests/visual_sources_test.py
/usr/lib/qt6/bin/qmlformat custom/plasma-widgets/vibed-dock/contents/ui/main.qml >/dev/null
shot_path=$(mktemp /tmp/vibed-glass-check.XXXXXX.png)
trap 'rm -f "$shot_path"' EXIT
QT_QPA_PLATFORM=offscreen python3 custom/glass/demo.py --shot "$shot_path"
python3 - "$shot_path" <<'PY'
from pathlib import Path
import struct
import sys

data = Path(sys.argv[1]).read_bytes()
assert data[:8] == b"\x89PNG\r\n\x1a\n"
assert struct.unpack(">II", data[16:24]) == (1000, 640)
PY
python3 -m json.tool custom/theme/vibed-theme.json >/dev/null
xmllint --noout custom/kwin-liquid-glass/vibed-liquid-glass.xml

cmake -S custom/kwin-liquid-glass -B /tmp/vibed-liquidglass-build \
  -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build /tmp/vibed-liquidglass-build --verbose
glslangValidator -S frag custom/kwin-liquid-glass/shaders/liquidglass.frag

cmake -S custom/kwin-stock-blur-fork -B /tmp/vibed-stock-blur-build \
  -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build /tmp/vibed-stock-blur-build --verbose
