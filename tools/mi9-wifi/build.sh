#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
mkdir -p build/classes
jar=build/r8-8.3.37.jar
digest=59753e70a74f918389cc87f1b7d66b5c0862932559167425708ded159e3de439
if [[ ! -f "$jar" ]]; then
    curl -fL --retry 2 \
        https://dl.google.com/dl/android/maven2/com/android/tools/r8/8.3.37/r8-8.3.37.jar \
        -o "$jar.download"
    printf '%s  %s\n' "$digest" "$jar.download" | sha256sum -c -
    mv -f -- "$jar.download" "$jar"
fi
printf '%s  %s\n' "$digest" "$jar" | sha256sum -c -
javac --release 8 -encoding UTF-8 -d build/classes WifiBridge.java
java -cp "$jar" com.android.tools.r8.D8 --min-api 30 --output build/wifi.jar build/classes/WifiBridge*.class
sha256sum build/wifi.jar
