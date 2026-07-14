# VideoSplitter

Intelligent video splitting tool. Four modes: time-based, scene-based, content event, and keyframe.

## Quick Start

```bash
pip install -r requirements.txt
python -m videosplitter
```

## Modes

- **Time** - Split every N seconds/minutes
- **Scene** - Detect scene changes (cut, fade, wipe, dissolve)
- **Event** - Detect speech, faces, on-screen text, or motion
- **Keyframe** - Split at I-frames only (no re-encoding)

## Output

- Video segments (original codec, stream copy)
- JSON metadata with segment timings, transition type, confidence

## End-User Distribution

End users get a pre-built directory containing:
- `videosplitter` or `videosplitter.exe` launcher
- `python/` embedded interpreter (or PyInstaller `_internal/`)
- `thirdparty/ffmpeg` and `thirdparty/ffprobe`

No Python or ffmpeg installation required.

## License

MIT. See `LICENSE`. ffmpeg is LGPL/GPL, see `thirdparty/LICENSE-FFMPEG`.