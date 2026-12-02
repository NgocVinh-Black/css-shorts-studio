#!/usr/bin/env bash
# Builds a finished Short (video + generated lo-fi music) in English and Vietnamese.
#
#   tools/build.sh <name> [bpm] [seed] [a|b]
#
# <name> is an effect in scenes/fx/<name>.js, or a standalone scene scenes/<name>.html.
# Output: out/<name>-en.mp4 and out/<name>-vi.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
name=${1:?usage: tools/build.sh <name> [bpm] [seed] [a|b]}
bpm=${2:-78}; seed=${3:-$(printf '%s' "$name" | cksum | cut -d' ' -f1)}; prog=${4:-a}
mkdir -p out/tmp

if [[ -f "scenes/fx/$name.js" ]]; then url() { echo "fx.html?fx=$name&lang=$1"; }
elif [[ -f "scenes/$name.html" ]]; then url() { echo "$name.html?lang=$1"; }
else echo "no scene named $name" >&2; exit 1; fi

for lang in en vi; do node tools/record.mjs "$(url $lang)" "out/tmp/$name-$lang.mp4" auto 30; done

D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "out/tmp/$name-en.mp4")
python3 -I tools/music.py "out/tmp/$name.raw.wav" "$D" "$bpm" "$seed" "$prog"
FO=$(python3 -c "print(max(0, $D - 2.2))")
ffmpeg -loglevel error -y -i "out/tmp/$name.raw.wav" \
  -af "lowpass=f=5200,aecho=0.8:0.5:60|110:0.25|0.15,afade=t=in:d=0.8,afade=t=out:st=$FO:d=2.2,loudnorm=I=-16:TP=-1.5" \
  -ar 44100 "out/tmp/$name.wav"

for lang in en vi; do
  ffmpeg -loglevel error -y -i "out/tmp/$name-$lang.mp4" -i "out/tmp/$name.wav" -map 0:v -map 1:a \
    -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "out/$name-$lang.mp4"
done
echo "done: out/$name-en.mp4 out/$name-vi.mp4 (${D}s)"
