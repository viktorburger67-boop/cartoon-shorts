#!/bin/bash
# bash build.sh <story-slug> <workdir> <out.mp4>   full build: sound + picture (about 12-16 min on 2 cores)
# Run it in the background (nohup) and wait. It resumes: finished halves are kept; delete <workdir>/seg_* after changing a shot.
set -e; cd "$(dirname "$0")"; S=$1; D=$2; O=$3
python3 audio.py $S $D
N=$(node render.mjs $S $D info | grep '^{' | python3 -c "import json,sys;print(json.load(sys.stdin)['N'])"); H=$((N/2)); A=$D/seg_00000.mp4; B=$D/seg_$(printf %05d $H).mp4
p=(); [ -f $A ] || { node render.mjs $S $D render 0 $H & p+=($!); }; [ -f $B ] || { node render.mjs $S $D render $H 99999 & p+=($!); }
for x in "${p[@]}"; do wait $x; done
ffmpeg -v error -y -i $A -i $B -i $D/final.wav -filter_complex "[0:v][1:v]concat=n=2:v=1[v]" -map "[v]" -map 2:a -c:v libx264 -crf 23 -maxrate 4800k -bufsize 9600k -preset medium -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart $O
ffmpeg -v error -y -i $O -vf "fps=40/$(ffprobe -v error -show_entries format=duration -of csv=p=0 $O),scale=200:-2,tile=10x4:padding=3" -frames:v 1 $D/qa.jpg
ffprobe -v error -show_entries stream=codec_name,width,height,duration -show_entries format=size -of compact $O; echo BUILD DONE
