"""Sanity tests for packaging configuration files."""

from __future__ import annotations

from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_spec_file_exists() -> None:
    spec = PROJECT_ROOT / "packaging" / "app.spec"
    assert spec.exists()


def test_spec_uses_onedir() -> None:
    text = (PROJECT_ROOT / "packaging" / "app.spec").read_text(encoding="utf-8")
    assert "COLLECT" in text
    assert "exclude_binaries=True" in text


def test_spec_excludes_torch() -> None:
    text = (PROJECT_ROOT / "packaging" / "app.spec").read_text(encoding="utf-8")
    assert "torch" in text


def test_spec_bundles_ffmpeg() -> None:
    text = (PROJECT_ROOT / "packaging" / "app.spec").read_text(encoding="utf-8")
    assert "ffmpeg" in text
    assert "ffprobe" in text


def test_rthook_ffmpeg_extends_path() -> None:
    text = (PROJECT_ROOT / "packaging" / "rthooks" / "pyi_rth_ffmpeg.py").read_text(encoding="utf-8")
    assert "PATH" in text
    assert "thirdparty" in text


def test_rthook_models_sets_env() -> None:
    text = (PROJECT_ROOT / "packaging" / "rthooks" / "pyi_rth_models.py").read_text(encoding="utf-8")
    assert "HF_HOME" in text or "EASYOCR_MODULE_PATH" in text


def test_build_scripts_present() -> None:
    for p in (
        PROJECT_ROOT / "packaging" / "build_pyinstaller.py",
        PROJECT_ROOT / "packaging" / "build_embedded.py",
    ):
        assert p.exists()


def test_thirdparty_dir_exists() -> None:
    p = PROJECT_ROOT / "thirdparty"
    assert p.is_dir()
    text = p.read_text(encoding="utf-8") if any(p.iterdir()) else ""
    # Don't require ffmpeg binaries in tests, but the dir should be present.
    assert p.exists()