#!/bin/bash
# uso: montar.sh lista.txt musica.mp3 saida.mp4 [fps_dos_quadros=30]   lista.txt = caminhos dos PNG em ordem, um por linha
set -e; L=$1;M=$2;O=$3;F=${4:-30};D=$(dirname "$(realpath "$0")");awk -v f=$F '{print "file \x27"$0"\x27\nduration "1/f}' "$L" > /tmp/_l.txt
N=$(wc -l < "$L");T=$(python3 -c "print($N/$F)");FO=$(python3 -c "print(max(0,$N/$F-0.7))")
I="fps=30";[ "$F" != 30 ] && I="fps=$F,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:scd=fdiff:scd_threshold=8"
ffmpeg -v error -y -f concat -safe 0 -i /tmp/_l.txt -loop 1 -i "$D/frame.png" -stream_loop -1 -i "$M" -filter_complex "[0:v]$I,format=rgb24,hqdn3d=0:0:3:3,scale=1080:1482:flags=lanczos,eq=saturation=1.1:contrast=1.05,unsharp=5:5:0.6,pad=1080:1920:0:219[a];[a][1:v]overlay=0:0:shortest=1,format=yuv420p[v];[2:a]loudnorm=I=-14.5:TP=-1.5,afade=t=out:st=$FO:d=0.7[s]" -map "[v]" -map "[s]" -t $T -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -ar 44100 -movflags +faststart "$O"
