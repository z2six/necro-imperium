#!/usr/bin/env bash
# package.sh <version>  -> /mnt/project-files/necro-alpha/necro-alpha-<v>.zip + apks + README
set -e; V=$1; cd /home/claude/necro
rm -rf /tmp/pkg && mkdir -p /tmp/pkg/necro-alpha/apk && cp android/dist/*$V*.apk /tmp/pkg/necro-alpha/apk/ && cp README.md /tmp/pkg/necro-alpha/
for d in art game android; do tar --exclude node_modules --exclude 'dist-*' --exclude __pycache__ --exclude 'android/dist' --exclude 'android/build' --exclude '.env' -cf - $d | tar -xf - -C /tmp/pkg/necro-alpha/; done
cd /tmp/pkg && zip -qr necro-alpha-$V.zip necro-alpha && cp necro-alpha-$V.zip necro-alpha/apk/*.apk necro-alpha/README.md /mnt/project-files/necro-alpha/ && ls /mnt/project-files/necro-alpha/
