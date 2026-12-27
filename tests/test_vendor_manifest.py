"""sync_vendor.py 的单元测试（不依赖接入仓存在）。

守护「vendor 唯一源」机制本身：
    1. SYNC_FILES 恰好覆盖 CONTRACT.md §7 约定的 4 个文件；
    2. manifest_lines 对给定 core 根产出确定性的 SHA256 清单；
    3. check_target 能识别「缺失 / 不一致 / 清单过期 / 缺清单」四种漂移。
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pytest

# 让 scripts/ 可导入（本测试只 import 模块，不执行 main）
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import sync_vendor  # noqa: E402


def test_sync_files_cover_contract_scope():
    """CONTRACT §7 约定同步 finance/units/__init__/LICENSE 四份。"""
    assert set(sync_vendor.SYNC_FILES.values()) == {
        "finance.py",
        "units.py",
        "__init__.py",
        "LICENSE",
    }
    assert len(sync_vendor.SYNC_FILES) == 4


def _make_core_root(tmp_path: Path) -> Path:
    """搭建一个最小 core 根目录，含 src/powerpath_core/*.py 与 LICENSE。"""
    core_root = tmp_path / "core"
    for src_rel in sync_vendor.SYNC_FILES:
        p = core_root / src_rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"content-of-{src_rel}", encoding="utf-8")
    return core_root


def test_manifest_lines_deterministic(tmp_path):
    """清单行 = <sha256>  <relpath>，按固定顺序，字节一致。"""
    core_root = _make_core_root(tmp_path)
    lines = sync_vendor.manifest_lines(core_root)
    assert len(lines) == 4
    # 每行格式：sha256 + 两个空格 + vendor 相对文件名
    for line, src_rel in zip(lines, sync_vendor.SYNC_FILES):
        h, name = line.split("  ")
        vendor_rel = sync_vendor.SYNC_FILES[src_rel]
        assert name == vendor_rel
        assert len(h) == 64
        expected_content = f"content-of-{src_rel}".encode()
        assert h == hashlib.sha256(expected_content).hexdigest()


def test_check_target_all_ok(tmp_path):
    core_root = _make_core_root(tmp_path)
    vendor = tmp_path / "vendor"
    sync_vendor.sync_target(core_root, vendor)
    assert sync_vendor.check_target(core_root, vendor) is True


def test_check_target_missing_file(tmp_path):
    core_root = _make_core_root(tmp_path)
    vendor = tmp_path / "vendor"
    sync_vendor.sync_target(core_root, vendor)
    (vendor / "units.py").unlink()
    assert sync_vendor.check_target(core_root, vendor) is False


def test_check_target_mismatch(tmp_path):
    core_root = _make_core_root(tmp_path)
    vendor = tmp_path / "vendor"
    sync_vendor.sync_target(core_root, vendor)
    (vendor / "finance.py").write_text("被偷偷改过", encoding="utf-8")
    assert sync_vendor.check_target(core_root, vendor) is False


def test_check_target_stale_manifest(tmp_path):
    core_root = _make_core_root(tmp_path)
    vendor = tmp_path / "vendor"
    sync_vendor.sync_target(core_root, vendor)
    # 篡改清单但文件一致 → 清单过期仍判失败
    (vendor / sync_vendor.MANIFEST_NAME).write_text(
        "deadbeef  finance.py\n", encoding="utf-8"
    )
    assert sync_vendor.check_target(core_root, vendor) is False
