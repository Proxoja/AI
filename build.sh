#!/usr/bin/env bash
# APK yig'ish (Gradle'siz): aapt2 → javac → d8 → zipalign → apksigner
set -euo pipefail
cd "$(dirname "$0")"
SDK="${ANDROID_HOME:-/opt/android-sdk}"
BT="$SDK/build-tools/35.0.0"
JAR="$SDK/platforms/android-34/android.jar"
OUT=build
rm -rf "$OUT"; mkdir -p "$OUT/res" "$OUT/gen" "$OUT/classes" "$OUT/dex"

"$BT/aapt2" compile --dir app/res -o "$OUT/res/res.zip"
"$BT/aapt2" link -o "$OUT/unsigned.apk" -I "$JAR" --manifest app/AndroidManifest.xml \
    -A app/assets --java "$OUT/gen" --min-sdk-version 21 --target-sdk-version 34 \
    -0 ogg -0 webp "$OUT/res/res.zip"

javac -nowarn --release 8 -encoding UTF-8 -classpath "$JAR" -d "$OUT/classes" \
    $(find app/src "$OUT/gen" -name '*.java')
"$BT/d8" --release --min-api 21 --lib "$JAR" --output "$OUT/dex" $(find "$OUT/classes" -name '*.class')
(cd "$OUT/dex" && zip -q -j ../unsigned.apk classes.dex)

"$BT/zipalign" -f -p 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
KS="${KEYSTORE:-app/release.keystore}"
if [ ! -f "$KS" ]; then
  keytool -genkeypair -keystore "$KS" -alias uchimslova -keyalg RSA -keysize 2048 -validity 10000 \
      -storepass uchimslova -keypass uchimslova -dname "CN=Uchim Slova" >/dev/null 2>&1
fi
"$BT/apksigner" sign --ks "$KS" --ks-pass pass:uchimslova --ks-key-alias uchimslova \
    --out "$OUT/UchimSlova.apk" "$OUT/aligned.apk"
"$BT/apksigner" verify "$OUT/UchimSlova.apk"
ls -lh "$OUT/UchimSlova.apk"
