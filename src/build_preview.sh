#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FRAMES="$ROOT/render/frames/frame_%04d.png"
OUT="$ROOT/preview/what_if_gravity_vanished_silent.mp4"
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
mkdir -p "$ROOT/preview"

ffmpeg -hide_banner -loglevel warning -y -framerate 12 -i "$FRAMES" \
  -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,tpad=stop_mode=clone:stop_duration=1,fps=24,trim=end_frame=720,setpts=N/(24*TB),scale=720:1280:flags=lanczos,eq=contrast=1.08:saturation=1.08:brightness=-0.015,drawtext=fontfile=${FONT}:text='WHAT IF GRAVITY VANISHED?':fontcolor=0xfff0d3:fontsize=40:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=96:enable='between(t,0.25,4.5)',drawtext=fontfile=${FONT}:text='FOR TEN SECONDS...':fontcolor=0xfff0d3:fontsize=36:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=106:enable='between(t,4.5,7.5)',drawtext=fontfile=${FONT}:text='THE RAIN BEGAN TO RISE.':fontcolor=0xfff0d3:fontsize=31:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=106:enable='between(t,7.5,12)',drawtext=fontfile=${FONT}:text='THE CITY LET GO.':fontcolor=0xfff0d3:fontsize=36:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=106:enable='between(t,12,15)',drawtext=fontfile=${FONT}:text='THEN GRAVITY RETURNED.':fontcolor=0xfff0d3:fontsize=34:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=106:enable='between(t,15,20)',drawtext=fontfile=${FONT}:text='EVERYTHING FELL AT ONCE.':fontcolor=0xfff0d3:fontsize=32:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=106:enable='between(t,20,26)',drawtext=fontfile=${FONT}:text='TEN SECONDS CHANGED EVERYTHING.':fontcolor=0xfff0d3:fontsize=27:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=106:enable='between(t,26,30)'" \
  -t 30 -an -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -movflags +faststart "$OUT"

echo "Wrote $OUT"
