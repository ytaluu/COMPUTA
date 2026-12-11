#!/bin/bash
# Cria o VoltFlow.app na Área de Trabalho (Mac).
# Uso: abra o Terminal nesta pasta e rode:  bash criar_app_mac.sh
set -e
RAIZ="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/Desktop/VoltFlow.app"
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS"

cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>VoltFlow</string>
<key>CFBundleExecutable</key><string>VoltFlow</string>
<key>CFBundleIdentifier</key><string>local.voltflow.app</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleVersion</key><string>0.1.0</string>
</dict></plist>
PLIST

cat > "$APP/Contents/MacOS/VoltFlow" <<LAUNCH
#!/bin/bash
open -a Terminal "$RAIZ/VoltFlow.command"
LAUNCH

chmod +x "$APP/Contents/MacOS/VoltFlow" "$RAIZ/VoltFlow.command"
xattr -dr com.apple.quarantine "$APP" "$RAIZ" 2>/dev/null || true
echo "Pronto: $APP"
echo "Se o Mac bloquear na primeira vez: clique com o botão direito > Abrir."
