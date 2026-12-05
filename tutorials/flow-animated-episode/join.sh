#!/bin/bash
# Join 8 clips (s1.mp4 … s8.mp4 in the clips folder) into one episode with the score under them.
#   bash join.sh <clips folder> <score.wav> <out.mp4>
# Each clip is trimmed to 7.6 s, crossfaded 0.4 s into the next; the clips' own sound plays at 22% under the score.
set -e
C=$1; S=$2; O=$3; D=7.6; X=0.4; N=8
args=(); for i in $(seq 1 $N); do args+=(-ss 0.1 -t $D -i "$C/s$i.mp4"); done; args+=(-i "$S")
fc=""; for i in $(seq 0 $((N-1))); do fc+="[$i:v]fps=24,scale=1920:1080,setsar=1,format=yuv420p[v$i];[$i:a]aresample=48000,volume=0.22[a$i];"; done
pv=v0; pa=a0; off=$(echo "$D-$X" | bc)
for i in $(seq 1 $((N-1))); do fc+="[$pv][v$i]xfade=transition=fade:duration=$X:offset=$off[x$i];[$pa][a$i]acrossfade=d=$X[y$i];"; pv=x$i; pa=y$i; off=$(echo "$off+$D-$X" | bc); done
T=$(echo "$N*$D-($N-1)*$X" | bc)
fc+="[$pv]fade=t=in:st=0:d=0.6,fade=t=out:st=$(echo "$T-1.2" | bc):d=1.2[vout];"
fc+="[$N:a]atrim=0:$T,afade=t=in:st=0:d=0.5,afade=t=out:st=$(echo "$T-2.5" | bc):d=2.5,volume=0.9[mus];[mus][$pa]amix=inputs=2:duration=first:normalize=0[aout]"
ffmpeg -y "${args[@]}" -filter_complex "$fc" -map "[vout]" -map "[aout]" -c:v libx264 -crf 18 -c:a aac -b:a 192k -movflags +faststart "$O"
