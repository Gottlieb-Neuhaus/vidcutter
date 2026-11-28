#!/usr/bin/env bash
# Build a development-only Ubuntu 26.04 package from the compiled source.
set -euo pipefail
cd "$(dirname "$0")/.."
version="$(/usr/bin/python3 -c 'import vidcutter; print(vidcutter.__version__)')+dev${GITHUB_RUN_NUMBER:-1}"
arch="$(dpkg --print-architecture)"
root="$(mktemp -d)"
trap 'rm -rf "$root"' EXIT
app="$root/usr/lib/vidcutter"
mkdir -p "$app/vidcutter/libs" "$root/usr/bin" "$root/DEBIAN"
# Keep the compiled extension and all Python modules, not build debris.
install -m 644 vidcutter/*.py "$app/vidcutter/"
install -m 644 vidcutter/libs/*.py "$app/vidcutter/libs/"
install -m 644 vidcutter/libs/mpv*.so "$app/vidcutter/libs/"
cat > "$root/usr/bin/vidcutter" <<'LAUNCHER'
#!/bin/sh
export PYTHONPATH="/usr/lib/vidcutter"
exec /usr/bin/python3 -m vidcutter "$@"
LAUNCHER
chmod 755 "$root/usr/bin/vidcutter"
appid=com.ozmartians.VidCutter
mkdir -p "$root/usr/share/applications" "$root/usr/share/mime/packages" "$root/usr/share/doc/vidcutter"
sed 's/^Name=VidCutter$/Name=VidCutter (Development)/;s/^X-GNOME-FullName=VidCutter$/X-GNOME-FullName=VidCutter (Development)/' \
  "data/desktop/$appid.desktop" > "$root/usr/share/applications/$appid.desktop"
install -m 644 "data/mime/$appid.xml" "$root/usr/share/mime/packages/"
cp -a data/icons/hicolor "$root/usr/share/"
install -m 644 LICENSE "$root/usr/share/doc/vidcutter/copyright"
install -m 644 README.md DEVELOPMENT.md "$root/usr/share/doc/vidcutter/"
gzip -9cn CHANGELOG > "$root/usr/share/doc/vidcutter/changelog.gz"
cat > "$root/DEBIAN/control" <<CONTROL
Package: vidcutter
Version: $version
Architecture: $arch
Maintainer: VidCutter development fork <https://github.com/Gottlieb-Neuhaus/vidcutter>
Depends: python3 (>= 3.14), python3 (<< 3.15), python3-pyqt5, python3-pyqt5.qtopengl, python3-opengl, python3-simplejson, libmpv2, ffmpeg, mediainfo
Section: video
Priority: optional
Homepage: https://github.com/Gottlieb-Neuhaus/vidcutter
Description: VidCutter development build for Ubuntu 26.04
 Native test build of the GPL-licensed VidCutter media cutter and joiner.
 Based on upstream VidCutter by Pete Alexandrou.
CONTROL
mkdir -p dist
dpkg-deb --root-owner-group --build "$root" "dist/vidcutter_${version}_${arch}.deb"
