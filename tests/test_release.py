"""release.py 的纯函数测试（不触发真实 git / 文件改动）。

只测：版本号正则匹配、current_versions 对固定内容的一致性检测。
不跑 main()（它会真的改文件 + 跑 git）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import release  # noqa: E402


def test_version_regex_matches_init():
    assert release.VERSION_RE.search('__version__ = "0.1.0"').group(1) == "0.1.0"
    assert release.VERSION_RE.search('__version__ = "1.2.3"').group(1) == "1.2.3"
    assert release.VERSION_RE.search('__version__ = "0.1.0-alpha"') is None


def test_pyproject_version_regex():
    assert release.PYPROJECT_VERSION_RE.search('version = "0.1.0"').group(2) == "0.1.0"
    assert release.PYPROJECT_VERSION_RE.search('version = "1.2.3"').group(2) == "1.2.3"
    # 不应匹配 requires 里的 version 字样
    assert release.PYPROJECT_VERSION_RE.search('requires = ["setuptools>=68"]') is None


def test_current_versions_consistent(tmp_path, monkeypatch):
    """两处版本一致时，current_versions 返回相同值。"""
    py = tmp_path / "pyproject.toml"
    init = tmp_path / "__init__.py"
    py.write_text('version = "0.1.0"\n', encoding="utf-8")
    init.write_text('__version__ = "0.1.0"\n', encoding="utf-8")

    monkeypatch.setattr(release, "PYPROJECT", py)
    monkeypatch.setattr(release, "INIT", init)
    v = release.current_versions()
    assert v == {"pyproject": "0.1.0", "__init__": "0.1.0"}


def test_current_versions_mismatch_detected(tmp_path, monkeypatch):
    """两处版本不一致时，current_versions 能读出来（由 main 判失败）。"""
    py = tmp_path / "pyproject.toml"
    init = tmp_path / "__init__.py"
    py.write_text('version = "0.1.0"\n', encoding="utf-8")
    init.write_text('__version__ = "0.1.1"\n', encoding="utf-8")

    monkeypatch.setattr(release, "PYPROJECT", py)
    monkeypatch.setattr(release, "INIT", init)
    v = release.current_versions()
    assert v == {"pyproject": "0.1.0", "__init__": "0.1.1"}
