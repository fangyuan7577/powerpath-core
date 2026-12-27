#!/usr/bin/env python
"""把 powerpath-core 的财务内核同步到各接入仓的 vendor 目录。

用法（在 powerpath-core 仓库根目录执行）：
    python scripts/sync_vendor.py [--check]

默认动作：
    1. 把 src/powerpath_core/{finance,units,__init__}.py 与根目录 LICENSE
       复制到每个 --target 指向的接入仓 vendor 目录；
    2. 复制后逐字节读回比对，不一致立即报错退出（不静默）；
    3. 在 vendor 目录生成/更新 VENDORED.sha256（记录 4 个文件的 SHA256）。

--check：
    只做「逐字节比对 + SHA256 清单核对」，不复制；用于 CI / 手工检查漂移。
    exit 0 = 一致；exit 1 = 存在漂移。

vendor 唯一源规则（见 CONTRACT.md §7）：
    以本仓库 tag 所指提交为唯一源，产品仓不得单独改动 vendor 副本。
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

# 需要同步的文件：源文件相对 core 根的路径 → 在 vendor 目录里的相对路径
SYNC_FILES: dict[str, str] = {
    "src/powerpath_core/finance.py": "finance.py",
    "src/powerpath_core/units.py": "units.py",
    "src/powerpath_core/__init__.py": "__init__.py",
    "LICENSE": "LICENSE",
}

MANIFEST_NAME = "VENDORED.sha256"

# 各接入仓的 vendor 目录（相对本仓库根目录）
DEFAULT_TARGETS: list[str] = [
    "../pv-calc/src/powerpath_core",
    "../wss-capopt/src/wss_capopt/_vendor/powerpath_core",
]


def sha256(path: Path) -> str:
    """计算文件的 SHA256，按 LF 换行归一化（与平台无关）。

    磁盘上 Windows 用 CRLF、git 仓库/CI 用 LF；若直接对原始字节取 hash，
    同一文件在不同 autocrlf 设置下 hash 不同，导致 VENDORED.sha256 不稳定。
    归一化为 LF 后，hash 只反映内容、不反映换行符。
    """
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def manifest_lines(core_root: Path) -> list[str]:
    """按固定顺序生成清单行：<sha256>  <relpath>"""
    lines = []
    for src_rel, vendor_rel in SYNC_FILES.items():
        p = core_root / src_rel
        lines.append(f"{sha256(p)}  {vendor_rel}")
    return lines


def check_target(core_root: Path, vendor_dir: Path) -> bool:
    """逐字节比对 vendor 目录与源目录；再核对 VENDORED.sha256 清单。

    返回 True 表示一致。
    """
    ok = True

    # 1) 逐字节比对
    for src_rel, vendor_rel in SYNC_FILES.items():
        src = core_root / src_rel
        dst = vendor_dir / vendor_rel
        if not dst.exists():
            print(f"  [缺失] {vendor_dir / vendor_rel}")
            ok = False
            continue
        if sha256(src) != sha256(dst):
            print(f"  [不一致] {vendor_dir / vendor_rel}")
            ok = False

    # 2) 核对清单（若存在）
    manifest = vendor_dir / MANIFEST_NAME
    if manifest.exists():
        expected = "\n".join(manifest_lines(core_root)) + "\n"
        actual = manifest.read_text(encoding="utf-8")
        if actual != expected:
            print(f"  [清单过期] {manifest}")
            ok = False
    else:
        print(f"  [缺清单] {vendor_dir / MANIFEST_NAME}")
        ok = False

    return ok


def sync_target(core_root: Path, vendor_dir: Path) -> None:
    vendor_dir.mkdir(parents=True, exist_ok=True)

    # 1) 复制
    for src_rel, vendor_rel in SYNC_FILES.items():
        shutil.copy2(core_root / src_rel, vendor_dir / vendor_rel)

    # 2) 复制后逐字节读回比对（防止半写/漏写）
    for src_rel, vendor_rel in SYNC_FILES.items():
        src = core_root / src_rel
        dst = vendor_dir / vendor_rel
        if sha256(src) != sha256(dst):
            raise RuntimeError(f"同步后校验失败：{vendor_dir / vendor_rel}")

    # 3) 写清单
    manifest = vendor_dir / MANIFEST_NAME
    manifest.write_text("\n".join(manifest_lines(core_root)) + "\n", encoding="utf-8")
    print(f"  已同步并校验：{vendor_dir}（含 {MANIFEST_NAME}）")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只校验不复制")
    parser.add_argument("--target", action="append", default=None,
                        help="vendor 目录（相对 core 根；可多次指定）")
    args = parser.parse_args()

    core_root = Path(__file__).resolve().parents[1]

    targets = args.target or DEFAULT_TARGETS
    resolved = [(core_root / t).resolve() for t in targets]

    # 逐个核验源文件存在（避免复制出半成品）
    for src_rel in SYNC_FILES:
        if not (core_root / src_rel).exists():
            print(f"缺少源文件：{core_root / src_rel}", file=sys.stderr)
            return 1

    failed = False
    for vendor_dir in resolved:
        print(f"目标：{vendor_dir}")
        if args.check:
            if not check_target(core_root, vendor_dir):
                failed = True
        else:
            try:
                sync_target(core_root, vendor_dir)
            except Exception as e:  # noqa: BLE001
                print(f"  失败：{e}", file=sys.stderr)
                failed = True

    if failed:
        print("\n存在漂移/缺失，见上。", file=sys.stderr)
        return 1
    print("\n全部一致。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
