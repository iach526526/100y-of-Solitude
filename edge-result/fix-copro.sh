#!/bin/bash
# fix-copro.sh — 修復 CORPRO 在 macOS 26 雙擊無法開啟的問題
# 重灌/更新 CORPRO 後執行一次: fix-copro.sh [CORPRO.app 路徑] (預設 /Applications)
set -e
APP="${1:-/Applications/CORPRO.app}"
[ -d "$APP" ] || { echo "找不到 $APP"; exit 1; }

# 1. 清除下載隔離標記（Gatekeeper 會擋 ad-hoc 簽名的下載 app）
xattr -dr com.apple.quarantine "$APP" 2>/dev/null || true

# 2+3. Info.plist 移除 LSEnvironment（macOS 26 launchd 拒絕 spawn, error 162）
#      stub 改用綁定 JRE（系統 Temurin 17 是 Intel 版, app 會靜默崩潰）
python3 - "$APP" <<'EOF'
import plistlib, sys, os
app = sys.argv[1]
p = os.path.join(app, 'Contents/Info.plist')
with open(p, 'rb') as f: d = plistlib.load(f)
d.pop('LSEnvironment', None)
d['CFBundleIdentifier'] = 'local.corpro'
with open(p, 'wb') as f: plistlib.dump(d, f)
stub = os.path.join(app, 'Contents/MacOS/universalJavaApplicationStub')
s = open(stub).read()
if 'ponytail: bundled JRE' not in s:
    s = s.replace('AppPackageRoot=$(pwd)\n',
        'AppPackageRoot=$(pwd)\n\n# ponytail: bundled JRE (LSEnvironment removed: macOS 26 launchd spawn error 162)\nJAVA_HOME="${AppPackageFolder}/Contents/PlugIns/jre.jre/Contents/Home"\n', 1)
    open(stub, 'w').write(s)
EOF

# 4. 重新 ad-hoc 簽名
codesign --force --sign - "$APP" >/dev/null 2>&1
echo "OK: $APP 已修復，雙擊即可開啟"
