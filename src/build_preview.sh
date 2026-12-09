#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FRAMES="$ROOT/render/frames/frame_%04d.png"
OUT="$ROOT/preview/what_if_time_stopped_silent.mp4"
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
mkdir -p "$ROOT/preview"

ffmpeg -hide_banner -loglevel warning -y -framerate 12 -i "$FRAMES" \
  -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=720:1280:flags=lanczos,eq=contrast=1.08:saturation=1.08:brightness=-0.025,drawtext=fontfile=${FONT}:text='WHAT IF TIME STOPPED?':fontcolor=0xfff0d3:fontsize=42:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=96:enable='between(t,0.25,2.6)',drawtext=fontfile=${FONT}:text='EVERYTHING HELD ITS BREATH.':fontcolor=0xfff0d3:fontsize=30:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=106:enable='between(t,2.6,5.0)',drawtext=fontfile=${FONT}:text='YOU GOT ONE MOMENT.':fontcolor=0xfff0d3:fontsize=34:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=106:enable='between(t,5.0,8.4)',drawtext=fontfile=${FONT}:text='WHAT WOULD YOU DO?':fontcolor=0xfff0d3:fontsize=38:borderw=2:bordercolor=0x101722@0.75:shadowcolor=0x000000@0.8:shadowx=0:shadowy=3:x=(w-text_w)/2:y=106:enable='between(t,8.4,12)'" \
  -an -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -movflags +faststart "$OUT"

echo "Wrote $OUT"
