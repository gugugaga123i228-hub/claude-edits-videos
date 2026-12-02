#!/bin/bash
# finalize.sh in.mp4 out.mp4 [mute_after_seconds]
in=$1; out=$2; m=${3:-9999}
ff="volume=enable='gte(t,$m)':volume=0,loudnorm=I=-10:TP=-1.0:LRA=9"
ffmpeg -v error -y -i "$in" -c:v copy -af "$ff" -ar 44100 -c:a aac -b:a 192k -movflags +faststart "$out"
