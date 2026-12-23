#!/bin/bash
# bash win_src/build.sh -> ClaudeEdits.exe in the repo root (needs Go 1.24+ and github.com/tc-hib/go-winres)
set -e; cd "$(dirname "$0")"; rm -rf assets; mkdir assets; cp -r ../app/index.html ../app/ava.png ../app/app.json ../app/c ../stats.json assets/
python3 - <<'P'
from PIL import Image, ImageDraw
a = Image.open('../app/ava.png').convert('RGBA'); n = min(a.size); a = a.crop((0, 0, n, n)).resize((1024, 1024), Image.LANCZOS)
m = Image.new('L', (1024, 1024), 0); ImageDraw.Draw(m).ellipse((8, 8, 1016, 1016), fill=255); a.putalpha(m); a.resize((256, 256), Image.LANCZOS).save('winres/icon.png')
P
V=$(grep -oP 'const version = "\K[^"]+' server.go).0.0
cat > winres/winres.json <<J
{"RT_GROUP_ICON":{"#1":{"0000":["icon.png"]}},"RT_MANIFEST":{"#1":{"0409":{"identity":{"name":"ClaudeEdits","version":"$V"},"description":"ИИ-эдиты","minimum-os":"win10","execution-level":"as invoker","dpi-awareness":"per monitor v2","use-common-controls-v6":true,"long-path-aware":true}}},
"RT_VERSION":{"#1":{"0000":{"fixed":{"file_version":"$V","product_version":"$V"},"info":{"0419":{"FileDescription":"ИИ-эдиты","ProductName":"ИИ-эдиты","OriginalFilename":"ClaudeEdits.exe","FileVersion":"$V","ProductVersion":"$V","CompanyName":"claude.edits2"}}}}}}
J
$(go env GOPATH)/bin/go-winres make --arch amd64 --in winres/winres.json
CGO_ENABLED=0 GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-s -w -H windowsgui" -o ../ClaudeEdits.exe .; ls -la ../ClaudeEdits.exe
