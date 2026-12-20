#!/usr/bin/env bash
# Membangun mesin playground: public/abap-compiler.js dan public/abap-runtime.js
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -d vendor/open-abap-core ]; then
  git clone -q https://github.com/open-abap/open-abap-core vendor/open-abap-core
  git -C vendor/open-abap-core checkout -q 2cb1c4bef686e87ae53de9c9b51fcd7552d4c8a2
fi
[ -d node_modules ] || npm ci
node lib.mjs
B="npx esbuild --bundle --format=iife --minify --keep-names --platform=browser --legal-comments=none --log-level=error
 --banner:js=/*Lisensi:lihat-THIRD_PARTY_NOTICES.txt*/ --inject:./inj.js
 --alias:crypto=./stubs.js --alias:node:crypto=./stubs.js --alias:url=./url.js --alias:fs=./url.js --alias:node:fs=./url.js --alias:path=./url.js
 --alias:sql.js=./node_modules/sql.js/dist/sql-asm.js"
$B compiler.entry.js --global-name=ABAPC --outfile=../public/abap-compiler.js
$B runtime.entry.js --global-name=ABAPR --outfile=../public/abap-runtime.js
node dumpcases.mjs
