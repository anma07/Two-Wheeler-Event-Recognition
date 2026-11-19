#!/usr/bin/env bash
# Generate the platform runner matching the locally installed Flutter SDK.
set -eu
cd "$(dirname "$0")"
if [ ! -d android ]; then
  tmp=$(mktemp -d)
  flutter create --no-pub --platforms=android --org org.technomagic --project-name technomagic_rides "$tmp/runner"
  cp -R "$tmp/runner/android" android
fi
python3 - <<'PY'
from pathlib import Path
main = Path("android/app/src/main/AndroidManifest.xml")
text = main.read_text()
if 'android.permission.INTERNET' not in text:
    main.write_text(text.replace('<application', '<uses-permission android:name="android.permission.INTERNET" />\n    <application', 1))
debug = Path("android/app/src/debug/AndroidManifest.xml")
text = debug.read_text()
if 'usesCleartextTraffic' not in text:
    debug.write_text(text.replace('</manifest>', '<application android:usesCleartextTraffic="true" />\n</manifest>'))
PY
flutter pub get
