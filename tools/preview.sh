#!/usr/bin/env bash
# Renders a few frames of a scene side by side, to check it before a full build.
#
#   tools/preview.sh <name> <lang> <t1> <t2> ...     -> out/preview/<name>.png
set -euo pipefail
cd "$(dirname "$0")/.."
name=$1; lang=$2; shift 2
if [[ -f "scenes/fx/$name.js" ]]; then u="fx.html?fx=$name&lang=$lang"; else u="$name.html?lang=$lang"; fi
mkdir -p out/tmp out/preview
node tools/record.mjs "$u" "tmp/still_$name" 0 0 "$(IFS=,; echo "$*")"
args=(); for t in "$@"; do args+=(-i "out/tmp/still_${name}_$t.png"); done
ffmpeg -loglevel error -y "${args[@]}" -filter_complex "hstack=$#,scale=$((300 * $#)):-1" "out/preview/$name.png"
for t in "$@"; do rm -f "out/tmp/still_${name}_$t.png"; done
echo "out/preview/$name.png"
