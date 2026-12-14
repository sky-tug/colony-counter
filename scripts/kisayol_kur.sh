#!/usr/bin/env bash
# Bir kez calistirilir: masaustune "Koloni Sayaci" simgesi koyar.
PROJE="$(cd "$(dirname "$0")/.." && pwd)"
# Masaustu klasoru: once ~/Desktop, yoksa sistemin bildirdigi klasor
MASAUSTU="$HOME/Desktop"
[ -d "$MASAUSTU" ] || MASAUSTU="$(xdg-user-dir DESKTOP 2>/dev/null)"
HEDEF="$MASAUSTU/koloni-sayaci.desktop"

chmod +x "$PROJE/scripts/demo_baslat.sh" "$PROJE/scripts/demo_durdur.sh"

cat > "$HEDEF" <<EOF
[Desktop Entry]
Type=Application
Name=Koloni Sayaci
Comment=CENG471 demo uygulamasini acar
Exec=$PROJE/scripts/demo_baslat.sh
Icon=applications-science
Terminal=false
EOF

chmod +x "$HEDEF"
gio set "$HEDEF" metadata::trusted true 2>/dev/null   # GNOME: "guvenilir" isaretle
cp "$HEDEF" "$HOME/.local/share/applications/" 2>/dev/null  # uygulama menusunde de gorunsun
echo "Kuruldu: $HEDEF"
