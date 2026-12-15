#!/bin/bash
# bash build.sh <workdir> <out.mp4>   run in the background; 15-25 min. Finished halves are kept, so run it again to resume.
set -e; cd "$1"; F=$(python3 -c "import json;print(round(json.load(open('tl.json'))['D']*30))"); H=$((F/2))
python3 snd.py; ffmpeg -v error -y -i mix.wav -af "loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000" mixf.wav
[ -f v1.mp4 ] || node render.mjs v 0 $H v1.mp4 > r1.log 2>&1 & [ -f v2.mp4 ] || node render.mjs v $H $F v2.mp4 > r2.log 2>&1 & wait
printf "file v1.mp4\nfile v2.mp4\n" > l.txt; ffmpeg -v error -y -f concat -safe 0 -i l.txt -i mixf.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "$2"
ffmpeg -v error -y -i "$2" -vf "fps=0.85,scale=200:-2,tile=10x5" -frames:v 1 -q:v 3 qa.jpg
ffmpeg -hide_banner -i "$2" -vf "freezedetect=n=-60dB:d=0.5,blackdetect=d=0.1" -an -f null - 2>&1 | grep -E "freeze_|black_" || true; ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$2"; echo BUILD DONE
