#!/usr/bin/env python
"""powerpath-core 发版辅助脚本（半自动，不自动 push / 打 tag）。

用法（在 core 根目录执行）：
    python scripts/release.py 0.1.1

按顺序执行：
    1. 校验工作区干净（无未提交改动）；
    2. 校验当前版本号一致（pyproject.toml ↔ src/powerpath_core/__init__.py）；
    3. 把两处版本号升到目标版本；
    4. 跑 sync_vendor.py（复制 + 逐字节校验 + 生成 VENDORED.sha256）；
    5. 跑 pytest；
    6. 打印后续人工步骤（git commit / tag / push / 各仓测试）。

不自动做的事（遵守「默认只提交、不推送」）：
    - 不 git commit / tag / push；
    - 不跑接入方全套测试（只提示）。

注意：
    - 破坏性变更（改函数签名/口径）才升 minor；纯文档/测试不动版本。
    - 升版后 vendor 的 VENDORED.sha256 会变，必须连同两个产品仓一起提交。
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

CORE_ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = CORE_ROOT / "pyproject.toml"
INIT = CORE_ROOT / "src" / "powerpath_core" / "__init__.py"

VERSION_RE = re.compile(r'__version__\s*=\s*"(\d+\.\d+\.\d+)"')
PYPROJECT_VERSION_RE = re.compile(r'(^version\s*=\s*)"(\d+\.\d+\.\d+)"', re.MULTILINE)


def current_versions() -> dict[str, str]:
    pyproject_text = PYPROJECT.read_text(encoding="utf-8")
    init_text = INIT.read_text(encoding="utf-8")
    m1 = PYPROJECT_VERSION_RE.search(pyproject_text)
    m2 = VERSION_RE.search(init_text)
    if not m1 or not m2:
        raise RuntimeError("找不到版本号（pyproject.toml 或 __init__.py）")
    return {"pyproject": m1.group(2), "__init__": m2.group(1)}


def run(cmd: list[str], cwd: Path = CORE_ROOT) -> None:
    print(f"  $ {' '.join(cmd)}")
    subprocess.run(cmd, cwd=cwd, check=True)


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2

    target = sys.argv[1]
    if not re.fullmatch(r"\d+\.\d+\.\d+", target):
        print(f"版本号格式错误：{target}（应为 x.y.z）", file=sys.stderr)
        return 2

    # 1) 工作区干净
    r = subprocess.run(["git", "status", "--porcelain"], cwd=CORE_ROOT,
                       capture_output=True, text=True, check=True)
    if r.stdout.strip():
        print("工作区不干净，先提交或清理：", file=sys.stderr)
        print(r.stdout, file=sys.stderr)
        return 1

    # 2) 当前版本一致
    cur = current_versions()
    if cur["pyproject"] != cur["__init__"]:
        print(f"版本号不一致：pyproject={cur['pyproject']}  __init__={cur['__init__']}",
              file=sys.stderr)
        return 1
    print(f"当前版本：{cur['pyproject']}")

    # 3) 升版（两处）
    pyproject_text = PYPROJECT.read_text(encoding="utf-8")
    init_text = INIT.read_text(encoding="utf-8")
    pyproject_text, n1 = PYPROJECT_VERSION_RE.subn(
        lambda m: f'{m.group(1)}"{target}"', pyproject_text)
    init_text, n2 = VERSION_RE.subn(
        lambda m: f'__version__ = "{target}"', init_text)
    if n1 != 1 or n2 != 1:
        print("版本号替换失败（应各替换 1 处）", file=sys.stderr)
        return 1
    PYPROJECT.write_text(pyproject_text, encoding="utf-8")
    INIT.write_text(init_text, encoding="utf-8")
    print(f"版本号已升到 {target}（pyproject.toml + __init__.py）")

    # 4) sync vendor
    print("\n同步 vendor：")
    run([sys.executable, "scripts/sync_vendor.py"])

    # 5) 跑测试
    print("\n跑测试：")
    run([sys.executable, "-m", "pytest", "-q"])

    # 6) 提示后续
    print(f"""
==== 后续人工步骤（未自动执行）====
1. git add -A && git commit -m "chore: 升版本 {target}"
2. git tag v{target} && git push origin main v{target}
3. 两个产品仓各跑：pytest（vendor 已同步，守护测试应全绿）
4. 提交两个产品仓（VENDORED.sha256 已变）：
   git -C ../pv-calc add src/powerpath_core/VENDORED.sha256 && git -C ../pv-calc commit -m "chore: vendor powerpath-core {target}"
   git -C ../wss-capopt add src/wss_capopt/_vendor/powerpath_core/VENDORED.sha256 && git -C ../wss-capopt commit -m "chore: vendor powerpath-core {target}"
""")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
