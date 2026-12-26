#!/bin/bash
# film/finish.sh SEGDIR wide|tall metal|flat NAME -> out/NAME.mp4 (master) and out/NAME-share.mp4 (lighter copy), both with sound
set -e; H=$(cd "$(dirname "$0")" && pwd); O=$H/out/$4; mkdir -p "$H/out"
ffmpeg -v error -y -i "$1/video_$2_$3.mp4" -i "$H/audio/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "$O.mp4"
ffmpeg -v error -y -i "$O.mp4" -c:v libx264 -preset medium -crf 19 -maxrate 24M -bufsize 48M -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart "$O-share.mp4"
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of default=nw=1 "$O-share.mp4"
