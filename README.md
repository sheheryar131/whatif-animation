# What If Animation

A silent vertical cinematic short developed from the `whatif-cinematic-pilot` branch. In this 30-second story, gravity disappears for ten seconds: rain and a small robot lift above a midnight city, then drop as gravity returns. A Poly Haven pocket watch anchors the opening image.

## Preview

[`preview/what_if_gravity_vanished_silent.mp4`](preview/what_if_gravity_vanished_silent.mp4) is the playable H.264 preview: 30 seconds, 720 × 1280, 24 fps, with no audio track. The scene and models are included so it can be inspected and rendered again.

## Render

Requirements: Blender 4.3+ and FFmpeg with `libx264`.

```bash
blender -b -t 8 --python src/render_short.py
bash src/build_preview.sh
```

The Blender script renders 12 fps PNG frames with Eevee Next; FFmpeg interpolates them to 24 fps, adds the on-screen lines, and writes the silent MP4 in `preview/`. The animated zero-gravity interval runs from 5 to 15 seconds.

## Source and assets

The WebGL pilot scene and capture source are retained under `whatif/` as the starting point for this adaptation. The Blender short uses the CC0 RobotExpressive and Pocket Watch models. See [`ASSET_SOURCES.md`](ASSET_SOURCES.md) for authors and license links. No paid resources, music, voice service, or YouTube upload are involved.
