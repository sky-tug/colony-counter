#!/usr/bin/env bash
# Run once: puts a "Colony Counter" icon on the desktop.
PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
# Desktop folder: ~/Desktop first, otherwise the folder the system reports
DESKTOP="$HOME/Desktop"
[ -d "$DESKTOP" ] || DESKTOP="$(xdg-user-dir DESKTOP 2>/dev/null)"
TARGET="$DESKTOP/colony-counter.desktop"

# remove the older shortcut with the Turkish name, if present
rm -f "$DESKTOP/koloni-sayaci.desktop" "$HOME/.local/share/applications/koloni-sayaci.desktop"

chmod +x "$PROJECT/scripts/start_demo.sh" "$PROJECT/scripts/stop_demo.sh"

cat > "$TARGET" <<EOF
[Desktop Entry]
Type=Application
Name=Colony Counter
Comment=Opens the CENG471 demo app
Exec=$PROJECT/scripts/start_demo.sh
Icon=applications-science
Terminal=false
EOF

chmod +x "$TARGET"
gio set "$TARGET" metadata::trusted true 2>/dev/null          # GNOME: mark as trusted
cp "$TARGET" "$HOME/.local/share/applications/" 2>/dev/null   # also show it in the app menu
echo "Installed: $TARGET"
