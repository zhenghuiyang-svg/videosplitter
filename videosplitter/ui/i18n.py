"""Lightweight internationalization module for VideoSplitter TUI.

Usage:
    from videosplitter.ui.i18n import t, set_lang, current_lang, toggle_lang

    set_lang("zh")
    t("welcome.title")       # -> "VideoSplitter 视频分割工具"
    t("common.back")         # -> "返回"

The current language is stored in a module-level variable so all screens
share the same setting without passing state around.

Language-change callbacks:
    Register a callback to be notified when the language changes so the UI
    can refresh its text.  The App registers the recompose handler once and
    every screen benefits automatically.
"""

from __future__ import annotations

from typing import Callable, Literal

Lang = Literal["en", "zh"]

_current_lang: Lang = "zh"
_on_change_callbacks: list[Callable[[], None]] = []

# ---------------------------------------------------------------------------
# Translation dictionaries
# ---------------------------------------------------------------------------

_EN: dict[str, str] = {
    # Welcome
    "welcome.title": "VideoSplitter",
    "welcome.subtitle": "Intelligent video splitting for time, scene, event, and keyframe modes.",
    "welcome.hint": "Press Enter to begin, q to quit.",
    "welcome.start": "Start",
    "welcome.lang": "中文",

    # Input source
    "input.title": "Step 1 of 6 - Choose a video",
    "input.label": "File path or URL:",
    "input.placeholder": "/path/to/video.mp4 or https://...",
    "input.load": "Load",
    "input.no_source": "Please enter a path or URL.",
    "input.load_failed": "Failed to load: {error}",

    # Mode select
    "mode.title": "Step 2 of 6 - Choose a split mode",
    "mode.time": "Time - cut every N seconds",
    "mode.scene": "Scene - detect scene transitions",
    "mode.event": "Event - detect content events (speech, face, text, motion)",
    "mode.keyframe": "Keyframe - split at I-frames (no re-encoding)",

    # Time params
    "params_time.title": "Step 3 of 6 - Time-mode parameters",
    "params_time.segment_duration": "Segment duration (s):",
    "params_time.min_segment_duration": "Min segment duration (s):",
    "params_time.align_keyframes": "Align to keyframes:",

    # Scene params
    "params_scene.title": "Step 3 of 6 - Scene-mode parameters",
    "params_scene.detector": "Detector:",
    "params_scene.threshold": "Threshold:",
    "params_scene.min_scene_length": "Min scene length (s):",
    "params_scene.det_content": "ContentDetector (hard cuts)",
    "params_scene.det_threshold": "ThresholdDetector (fades)",
    "params_scene.det_wipe_slide": "Wipe/Slide (optical flow)",
    "params_scene.det_dissolve": "Dissolve (bell-curve)",
    "params_scene.det_transnetv2": "TransNetV2 (deep learning)",

    # Event params
    "params_event.title": "Step 3 of 6 - Event-mode parameters",
    "params_event.event_types": "Event types:",
    "params_event.speech": "Speech",
    "params_event.face": "Face",
    "params_event.text": "Text",
    "params_event.motion": "Motion",
    "params_event.min_duration": "Min event duration (s):",
    "params_event.merge_gap": "Merge gap (s):",
    "params_event.whisper_model": "Whisper model:",

    # Keyframe params
    "params_keyframe.title": "Step 3 of 6 - Keyframe-mode parameters",
    "params_keyframe.min_gap": "Min gap between keyframes (s):",
    "params_keyframe.max_keyframes": "Max keyframes:",
    "params_keyframe.scene_change_only": "Scene change only:",

    # Output config
    "output.title": "Step 4 of 6 - Output configuration",
    "output.output_dir": "Output directory:",
    "output.filename_template": "Filename template:",
    "output.overwrite": "Overwrite existing:",
    "output.write_metadata": "Write metadata JSON:",
    "output.write_thumbnails": "Write thumbnails:",

    # Review
    "review.title": "Step 5 of 6 - Review",
    "review.source": "Source",
    "review.none": "(none)",
    "review.mode": "Mode",
    "review.active_config": "Active config",
    "review.output": "Output",
    "review.run": "Run",

    # Progress
    "progress.title": "Step 6 of 6 - Running",
    "progress.initializing": "Initializing...",
    "progress.detecting": "Detecting boundaries...",
    "progress.found_segments": "Found {count} segments. Writing files...",
    "progress.no_source": "No source loaded.",
    "progress.done": "Done. {count} segments in {dir}",
    "progress.error": "Error: {error}",

    # Common
    "common.back": "Back",
    "common.next": "Next",
    "common.quit": "Quit",

    # Video info panel
    "info.title": "Video Information",
    "info.no_video": "No video loaded",
    "info.path": "Path:",
    "info.duration": "Duration:",
    "info.size": "Size:",
    "info.fps": "FPS:",
    "info.codec": "Codec:",
    "info.container": "Container:",
    "info.bitrate": "Bitrate:",
    "info.audio": "Audio:",
    "info.yes": "yes",
    "info.no": "no",
    "info.kbps": "kbps",
}

_ZH: dict[str, str] = {
    # Welcome
    "welcome.title": "VideoSplitter 视频分割工具",
    "welcome.subtitle": "智能视频分割，支持时间、场景、事件和关键帧四种模式。",
    "welcome.hint": "按 Enter 开始，q 退出。",
    "welcome.start": "开始",
    "welcome.lang": "EN",

    # Input source
    "input.title": "第 1 步，共 6 步 - 选择视频",
    "input.label": "文件路径或 URL：",
    "input.placeholder": "C:\\视频.mp4 或 https://...",
    "input.load": "加载",
    "input.no_source": "请输入路径或 URL。",
    "input.load_failed": "加载失败：{error}",

    # Mode select
    "mode.title": "第 2 步，共 6 步 - 选择分割模式",
    "mode.time": "时间模式 - 每隔 N 秒切割",
    "mode.scene": "场景模式 - 检测场景切换",
    "mode.event": "事件模式 - 检测语音、人脸、文字、运动",
    "mode.keyframe": "关键帧模式 - 在 I 帧处切割（无损）",

    # Time params
    "params_time.title": "第 3 步，共 6 步 - 时间模式参数",
    "params_time.segment_duration": "片段时长（秒）：",
    "params_time.min_segment_duration": "最短片段时长（秒）：",
    "params_time.align_keyframes": "对齐到关键帧：",

    # Scene params
    "params_scene.title": "第 3 步，共 6 步 - 场景模式参数",
    "params_scene.detector": "检测器：",
    "params_scene.threshold": "阈值：",
    "params_scene.min_scene_length": "最短场景时长（秒）：",
    "params_scene.det_content": "内容检测器（硬切）",
    "params_scene.det_threshold": "阈值检测器（淡入淡出）",
    "params_scene.det_wipe_slide": "擦除/滑动（光流）",
    "params_scene.det_dissolve": "溶解（钟形曲线）",
    "params_scene.det_transnetv2": "TransNetV2（深度学习）",

    # Event params
    "params_event.title": "第 3 步，共 6 步 - 事件模式参数",
    "params_event.event_types": "事件类型：",
    "params_event.speech": "语音",
    "params_event.face": "人脸",
    "params_event.text": "文字",
    "params_event.motion": "运动",
    "params_event.min_duration": "最短事件时长（秒）：",
    "params_event.merge_gap": "合并间隔（秒）：",
    "params_event.whisper_model": "Whisper 模型：",

    # Keyframe params
    "params_keyframe.title": "第 3 步，共 6 步 - 关键帧模式参数",
    "params_keyframe.min_gap": "关键帧最小间隔（秒）：",
    "params_keyframe.max_keyframes": "最大关键帧数：",
    "params_keyframe.scene_change_only": "仅在场景切换处：",

    # Output config
    "output.title": "第 4 步，共 6 步 - 输出配置",
    "output.output_dir": "输出目录：",
    "output.filename_template": "文件名模板：",
    "output.overwrite": "覆盖已有文件：",
    "output.write_metadata": "输出元数据 JSON：",
    "output.write_thumbnails": "输出缩略图：",

    # Review
    "review.title": "第 5 步，共 6 步 - 确认",
    "review.source": "源文件",
    "review.none": "（无）",
    "review.mode": "模式",
    "review.active_config": "当前配置",
    "review.output": "输出",
    "review.run": "执行",

    # Progress
    "progress.title": "第 6 步，共 6 步 - 执行中",
    "progress.initializing": "初始化中...",
    "progress.detecting": "正在检测边界...",
    "progress.found_segments": "找到 {count} 个片段，正在写入文件...",
    "progress.no_source": "未加载视频。",
    "progress.done": "完成。{count} 个片段已保存至 {dir}",
    "progress.error": "错误：{error}",

    # Common
    "common.back": "返回",
    "common.next": "下一步",
    "common.quit": "退出",

    # Video info panel
    "info.title": "视频信息",
    "info.no_video": "未加载视频",
    "info.path": "路径：",
    "info.duration": "时长：",
    "info.size": "尺寸：",
    "info.fps": "帧率：",
    "info.codec": "编码：",
    "info.container": "容器：",
    "info.bitrate": "码率：",
    "info.audio": "音频：",
    "info.yes": "有",
    "info.no": "无",
    "info.kbps": "kbps",
}

_TRANSLATIONS: dict[Lang, dict[str, str]] = {
    "en": _EN,
    "zh": _ZH,
}


def current_lang() -> Lang:
    """Return the current UI language."""
    return _current_lang


def set_lang(lang: Lang) -> None:
    """Set the UI language globally and notify change callbacks."""
    global _current_lang
    _current_lang = lang
    for cb in _on_change_callbacks:
        cb()


def toggle_lang() -> Lang:
    """Toggle between en and zh. Returns the new language."""
    new: Lang = "zh" if _current_lang == "en" else "en"
    set_lang(new)
    return new


def on_lang_change(callback: Callable[[], None]) -> None:
    """Register a callback to be invoked when the language changes."""
    _on_change_callbacks.append(callback)


def off_lang_change(callback: Callable[[], None]) -> None:
    """Remove a previously registered language-change callback."""
    try:
        _on_change_callbacks.remove(callback)
    except ValueError:
        pass


def t(key: str, **kwargs: object) -> str:
    """Translate a key to the current language.

    Supports format placeholders: t("progress.found_segments", count=5)
    Falls back to the key itself if no translation found.
    """
    text = _TRANSLATIONS.get(_current_lang, _EN).get(key, key)
    if kwargs:
        text = text.format(**kwargs)
    return text
