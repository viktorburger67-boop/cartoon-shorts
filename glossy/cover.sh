#!/bin/bash
# bash cover.sh <workdir> <video.mp4>   adds thumb.jpg as the last 3 frames (0.1 s), so TikTok can use it as the cover.
# Prints COVER_MS: pass it to Buffer as assets[].video.metadata.thumbnailOffset. Run it once per video.
set -e; D=$1; V=$2; L=$(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$V")
ffmpeg -v error -y -i "$V" -loop 1 -framerate 30 -t 0.1 -i $D/thumb.jpg -filter_complex "[1:v]scale=1080:1920,setsar=1,format=yuv420p,scale=in_range=full:out_range=tv:out_color_matrix=bt709[t];[0:v]setsar=1[a];[a][t]concat=n=2:v=1[v];[0:a]apad=pad_dur=0.1[s]" -map "[v]" -map "[s]" -shortest -c:v libx264 -crf 22 -maxrate 4800k -bufsize 9600k -preset medium -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart $D/cover.tmp.mp4
mv $D/cover.tmp.mp4 "$V"; python3 -c "print('COVER_MS',int(($L+0.05)*1000))"
