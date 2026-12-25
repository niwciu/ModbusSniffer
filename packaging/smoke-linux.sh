#!/usr/bin/env bash
# Run only in a disposable CI container. No Python packages installed.
set -euo pipefail
case "${1:?distribution required}" in
  debian|ubuntu)
    export DEBIAN_FRONTEND=noninteractive
    apt-get update
    apt-get install -y --no-install-recommends \
      ca-certificates xvfb xauth xfonts-base xkb-data libegl1 libgl1 libgl1-mesa-dri \
      libfontconfig1 libdbus-1-3 libx11-6 libx11-xcb1 libxext6 libxrender1 libxrandr2 libxi6 libxfixes3 \
      libxkbcommon0 libxkbcommon-x11-0 libxcb1 libxcb-glx0 libxcb-render0 libxcb-shape0 \
      libxcb-xfixes0 libxcb-xkb1 libxcb-icccm4 libxcb-cursor0 libxcb-util1 \
      libxcb-render-util0 libxcb-image0 libxcb-keysyms1 libxcb-randr0 libxcb-shm0 \
      libxcb-sync1 libxcb-xinerama0 libwayland-client0 libwayland-cursor0 libwayland-egl1
    ;;
  arch)
    pacman -Syu --noconfirm --needed \
      xorg-server-xvfb xorg-xauth xorg-xkbcomp xkeyboard-config mesa libglvnd \
      fontconfig ttf-dejavu dbus libx11 libxext libxrender libxrandr libxi libxfixes \
      libxkbcommon libxkbcommon-x11 libxcb xcb-util xcb-util-wm xcb-util-cursor \
      xcb-util-renderutil xcb-util-image xcb-util-keysyms wayland
    ;;
  *) echo "Unsupported smoke-test distro: $1" >&2; exit 2 ;;
esac
getconf GNU_LIBC_VERSION
workdir=$(mktemp -d)
trap 'rm -rf "$workdir"' EXIT
mkdir -p "$workdir/bin" "$workdir/working"
tar -xzf "${2:?release archive required}" -C "$workdir/bin"
cd "$workdir/working"
# Force a real X11 plugin instead of offscreen: this specifically exercises
# the XKB/XCB integration which aborted on Arch Linux in v1.1.0.
export QT_QPA_PLATFORM=xcb
export QT_DEBUG_PLUGINS=1
timeout 90s xvfb-run -a "$workdir/bin/ModbusSniffer" --smoke-test --smoke-test-logs
# Reproduce starting a portable binary from an unrelated working directory.
grep -q 'Log path smoke test' "$workdir/bin"/logs/*.log
grep -q 'smoke,1,READ,42' "$workdir/bin"/csv_logs/*.csv
test ! -e logs
test ! -e csv_logs
echo "Standalone text and CSV paths passed on $1"
echo "Standalone GUI passed on $1 (X11)"
