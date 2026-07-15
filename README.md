# VideoSplitter

Intelligent video splitting tool with an interactive TUI wizard. Four splitting modes: time-based, scene-based, content event, and keyframe.

## Features

- **Time Split** - Split video at fixed intervals
- **Scene Split** - Detect scene changes (hard cut, fade, dissolve, wipe, deep learning)
- **Event Split** - Detect content events (speech, face, OCR text, motion)
- **Keyframe Split** - Split at I-frame boundaries (lossless, no re-encoding)
- **TUI Wizard** - Step-by-step interactive interface (Textual)
- **JSON Metadata** - Segment timings, transition types, confidence scores
- **Thumbnail Generation** - Auto-generate thumbnails per segment
- **Stream Copy** - Default output uses original codec (no re-encode)
- **Cross-Platform** - Windows 10+ and Linux x86_64

## Requirements

| Item | Minimum Version |
|------|----------------|
| Python | 3.12+ |
| ffmpeg | Any version (with ffprobe) |
| OS | Windows 10+ or Linux x86_64 |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/zhenghuiyang-svg/videosplitter.git
cd videosplitter
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux
source .venv/bin/activate
```

### 3. Install dependencies

**Minimal install** (core features only: time split, keyframe split, TUI):

```bash
pip install -e .
pip install textual>=0.79,<0.90 rich>=13.7 pydantic>=2.7,<3.0 scenedetect>=0.6.5,<0.8 opencv-python>=4.10 numpy>=2.0 Pillow>=10.4
```

**Full install** (all features: speech, face, OCR, motion detection):

```bash
pip install -e .
pip install -r requirements.txt
```

> `face-recognition` and `dlib` require CMake and Visual Studio Build Tools on Windows. If you don't need face detection, skip them — other features work fine without them.

### 4. Set up ffmpeg

Place `ffmpeg` and `ffprobe` in the project's `thirdparty/` directory:

```powershell
# Windows - copy from your ffmpeg installation
copy "C:\path\to\ffmpeg\bin\ffmpeg.exe" thirdparty\
copy "C:\path\to\ffmpeg\bin\ffprobe.exe" thirdparty\
```

```bash
# Linux - download static build
mkdir -p thirdparty
curl -L https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz -o /tmp/ffmpeg.tar.xz
tar -xJf /tmp/ffmpeg.tar.xz -C /tmp/
cp /tmp/ffmpeg-*-amd64-static/ffmpeg thirdparty/
cp /tmp/ffmpeg-*-amd64-static/ffprobe thirdparty/
chmod +x thirdparty/ffmpeg thirdparty/ffprobe
```

ffmpeg lookup priority:
1. `thirdparty/ffmpeg(.exe)`
2. `thirdparty/` (other locations)
3. System `PATH`

### 5. Verify installation

```bash
python -m videosplitter
# Output: VideoSplitter 0.1.0

python -c "from videosplitter.utils.ffmpeg import find_ffmpeg; print(find_ffmpeg())"
# Should output the path to thirdparty/ffmpeg
```

## Usage

### Start TUI

```bash
python -m videosplitter
```

The interactive wizard has 6 steps:

| Step | Description |
|------|-------------|
| Step 1 | Enter video file path or URL |
| Step 2 | Select split mode |
| Step 3 | Configure mode-specific parameters |
| Step 4 | Configure output options |
| Step 5 | Preview and confirm |
| Step 6 | Execute split |

### Split Modes

#### Mode 1: Time Split

Split video at fixed time intervals.

| Parameter | Default | Description |
|-----------|---------|-------------|
| Segment duration (s) | 60 | Duration of each segment |
| Min segment duration (s) | 1 | Discard segments shorter than this |
| Align to keyframes | No | Avoid visual artifacts at cut points |

**Best for:** Splitting long videos into equal parts, cutting meeting recordings by minute.

#### Mode 2: Scene Split

Detect scene changes (cuts, fades, etc.) and split at transitions.

| Parameter | Default | Description |
|-----------|---------|-------------|
| Detector | content | Detector type (see below) |
| Threshold | 27 | Detection sensitivity (lower = more sensitive) |
| Min scene length (s) | 1.5 | Minimum scene duration |

**Detector types:**

| Detector | Detects | Notes |
|----------|---------|-------|
| ContentDetector | Hard cuts | Sudden visual change, most common |
| ThresholdDetector | Fades | Brightness threshold |
| Wipe/Slide | Wipe/slide transitions | Optical flow histogram |
| Dissolve | Dissolve transitions | Inter-frame difference bell curve |
| TransNetV2 | Deep learning | Requires onnxruntime, highest accuracy |

**Best for:** Film/editing material extraction, ad detection, shot analysis.

#### Mode 3: Event Split

Detect content events (speech, faces, text, motion) and split by event.

| Parameter | Default | Description |
|-----------|---------|-------------|
| Event types | speech | Multi-select: speech/face/text/motion |
| Min event duration (s) | 1 | Minimum event duration |
| Merge gap (s) | 0.5 | Merge events closer than this |
| Whisper model | base | Speech transcription model size |

**Event types:**

| Event | Dependency | Description |
|-------|------------|-------------|
| Speech | faster-whisper | Segments with speech, includes transcript |
| Face | opencv-python | Segments with visible faces |
| Text (OCR) | easyocr | Segments with on-screen text |
| Motion | opencv-python | Segments with significant motion |

**Best for:** Extracting spoken segments, finding subtitled frames, filtering motion shots.

#### Mode 4: Keyframe Split

Split at I-frame boundaries — no re-encoding, fastest, lossless.

| Parameter | Default | Description |
|-----------|---------|-------------|
| Min gap (s) | 2 | Minimum interval between keyframes |
| Max keyframes | 10000 | Maximum number of keyframes |
| Scene change only | No | Only split at scene-change keyframes |

**Best for:** Fast lossless splitting, GOP structure analysis.

### Output Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| Output directory | ./output | Output folder |
| Filename template | {base}\_{index:04d}{ext} | File naming pattern |
| Overwrite existing | No | Overwrite existing files |
| Write metadata JSON | Yes | Output split metadata |
| Write thumbnails | Yes | Generate thumbnail per segment |

### Output Files

Each split produces:

```
output/
├── video_0000.mp4           # Segments
├── video_0001.mp4
├── video_0002.mp4
├── video_0000.jpg            # Thumbnails
├── video_0001.jpg
├── video_0002.jpg
└── video_metadata.json       # Metadata
```

**Metadata JSON example:**

```json
{
  "schema_version": 1,
  "created_at": "2026-07-14T12:00:00+08:00",
  "source": {
    "path": "input.mp4",
    "duration_seconds": 120.0,
    "width": 1920,
    "height": 1080,
    "fps": 30.0,
    "codec": "h264",
    "container": "mp4",
    "bitrate": 5000000,
    "has_audio": true
  },
  "mode": "scene",
  "error_mode": "tolerant",
  "segments": [
    {
      "index": 0,
      "start_seconds": 0.0,
      "end_seconds": 3.24,
      "duration_seconds": 3.24,
      "reason": "leading segment",
      "transition": "unknown",
      "confidence": 1.0,
      "thumbnail_seconds": 1.62,
      "description": ""
    },
    {
      "index": 1,
      "start_seconds": 3.24,
      "end_seconds": 45.8,
      "duration_seconds": 42.56,
      "reason": "hard_cut transition",
      "transition": "hard_cut",
      "confidence": 0.95,
      "thumbnail_seconds": 24.52,
      "description": ""
    }
  ]
}
```

## Building & Packaging

### PyInstaller (--onedir)

Build a standalone executable directory. Users don't need Python installed.

```bash
pip install pyinstaller>=6.0
python packaging/build_pyinstaller.py
```

Output at `dist/videosplitter/`:
- `videosplitter.exe` (main program)
- `_internal/` (dependencies)
- `thirdparty/` (ffmpeg/ffprobe)

### Embedded Python

Bundle a complete Python runtime using python-build-standalone.

```bash
python packaging/build_embedded.py
```

Output at `dist/videosplitter/`:
- `videosplitter.bat` (Windows launcher)
- `videosplitter.sh` (Linux launcher)
- `python/` (standalone Python runtime)
- `site-packages/` (dependencies)
- `thirdparty/` (ffmpeg/ffprobe)

### Distribute to end users

Package the `dist/videosplitter/` directory as a zip:

```powershell
# Windows
Compress-Archive -Path dist\videosplitter -DestinationPath videosplitter-0.1.0-win64.zip
```

```bash
# Linux
cd dist && tar -czf ../videosplitter-0.1.0-linux64.tar.gz videosplitter/
```

Users unzip and run `videosplitter.exe` or `videosplitter.bat` directly — no installation needed.

## Development

### Run tests

```bash
# All tests
pytest tests/ -v

# Unit tests only (skip ffmpeg-dependent integration tests)
pytest tests/ -v -m "not integration"

# Specific modules
pytest tests/test_time_splitter.py tests/test_scene_splitter.py -v
```

### Lint & type check

```bash
ruff check .
mypy videosplitter/
```

## FAQ

### ffmpeg not found?

Ensure `thirdparty/` contains `ffmpeg.exe` and `ffprobe.exe` (Windows) or `ffmpeg` and `ffprobe` (Linux).

### face-recognition installation fails on Windows?

You need to install first:
1. [CMake](https://cmake.org/download/)
2. [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) (select "Desktop development with C++")

If you don't need face detection, skip this dependency — other features work fine without it.

### Split videos have visual artifacts / stuttering?

This happens when cut points don't align with keyframes. Solutions:
- Use **Keyframe mode** (pure keyframe cutting, lossless)
- Enable **Align to keyframes** in Time/Scene modes

### Speech detection returns no results?

- Confirm the video has an audio track (`has_audio: true` in metadata)
- First run downloads the Whisper model (~150MB), requires internet
- Try lowering `Min event duration`

### TUI shows garbled text?

Ensure your terminal supports UTF-8. Windows Terminal and PowerShell 7+ support it by default. For CMD:

```cmd
chcp 65001
python -m videosplitter
```

## License

MIT License. See [LICENSE](LICENSE).

Note: ffmpeg bundled in `thirdparty/` is LGPL/GPL licensed. See `thirdparty/LICENSE-FFMPEG`.
