#!/bin/bash
# SDK=/path KEY=/path/key.jks PASS=... bash apk_src/build.sh   (the key is NOT in this public repo)
set -e; cd "$(dirname "$0")"; B=$SDK/build-tools/35.0.0; J=$SDK/platforms/android-34/android.jar; O=$(mktemp -d); mkdir $O/a $O/c $O/g
cp -r ../app/index.html ../app/ava.png ../app/app.json ../app/c ../stats.json $O/a/; $B/aapt2 compile --dir res -o $O/r.zip; $B/aapt2 link -o $O/u.apk -I $J --manifest AndroidManifest.xml -A $O/a --java $O/g $O/r.zip
javac -nowarn -source 8 -target 8 -bootclasspath $J -d $O/c $(find src $O/g -name '*.java') 2>&1 | grep -v "^warning\|^Note\|^[0-9]* warn" || true
$B/d8 --release --min-api 24 --lib $J --output $O $(find $O/c -name '*.class'); (cd $O && zip -q u.apk classes.dex); $B/zipalign -f 4 $O/u.apk $O/z.apk
$B/apksigner sign --ks $KEY --ks-pass pass:$PASS --out ../ClaudeEdits.apk $O/z.apk; $B/apksigner verify ../ClaudeEdits.apk && $B/aapt2 dump badging ../ClaudeEdits.apk | head -4; ls -la ../ClaudeEdits.apk
