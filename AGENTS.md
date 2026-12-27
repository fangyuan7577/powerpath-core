# AGENTS.md · powerpath-core 项目专属约束

> 通用协作纪律（编辑 / 编码铁律 / 验证 / 缺陷 / Git / README 风格）见工作区根 `AGENTS.md`，会自动加载，本文件不再重复。
> 本文件只写「本项目专属」内容与差异；两者冲突时，以本文件更具体的条款为准。

《powerpath-core —— PowerPath 家族共享财务口径内核》：纯 Python + numpy 的财务原语库，供 wss-capopt / pv-calc 等接入仓通过各自薄适配层复用。
代码位于 `src/powerpath_core`，测试位于 `tests`。

**定位钉死为「纯数学、无单位假设」的财务内核：不收物理模型 / UI / 编排 / CLI / 融资税务。** 可信度上限 = 口径契约（`CONTRACT.md`）的执行程度。

## 1. 允许改动 / 需授权清单

- ✅ **只改**：`README.md`、`CONTRIBUTING.md`、`tests/`（补测试）、`pyproject.toml` 元数据（classifiers / urls 等，不动版本与依赖语义）。
- ⛔ **需授权（改动前必须先问用户，并注明「本次经授权改动了 `<文件>`」）**：
  - `src/powerpath_core/finance.py`（NPV / 回收期 / LCOE / IRR 二分法的实现与口径）
  - `src/powerpath_core/units.py`（单位换算原语）
  - `src/powerpath_core/__init__.py`（对外导出与 `__version__`）
  - `CONTRACT.md`（口径契约：现金流约定、折现约定、函数级契约、vendor 唯一源规则）
- 上述文件直接决定**所有接入方**的结果可信度：任何签名 / 口径 / 返回值变更会波及 wss-capopt、pv-calc，必须先在 `CONTRACT.md` 记录迁移说明。

## 2. 内核红线（CONTRACT.md 的浓缩，改动时先对照）

- **现金流数组约定**：`cashflows[0]` = year0 投资（负数），`cashflows[1..n]` = 运营年净现金流。内核不做「投资单列 + 净收益列表」拆分。
- **折现约定**：`rate` 为小数（0.07 = 7%）；`rate <= -1` 抛 `ValueError`（不是返回 None）；折现因子 `(1+rate)^t`，`t=0` 的投资折现因子为 1。
- **只收纯数学、无单位假设**：单位换算、opex 年增长展开、None/inf 哨兵映射全部由接入方适配层负责。
- **边界行为**：`payback`/`discounted_payback` 未回本返回 `inf`；`lcoe` 折现发电量 ≤0 返回 `inf`；`irr_bisection` 无变号返回 `nan`。

## 3. vendor 唯一源规则（★）

- **以本仓库 tag 所指提交为唯一源**，产品仓不得单独改动 vendor 副本。
- 接入位置：wss-capopt → `wss_capopt/_vendor/powerpath_core/`；pv-calc → `src/powerpath_core/`。
- 同步内容：`finance.py` / `units.py` / `__init__.py` 三份 `.py` 逐字节一致 + 根目录 `LICENSE`。
- **同步命令**：在 core 根执行 `python scripts/sync_vendor.py`（复制 + 逐字节校验 + 生成 `VENDORED.sha256`）；`python scripts/sync_vendor.py --check` 只校验不复制，用于 CI / 手工查漂移。
- 同步流程：改 core → 升版本 + tag → `python scripts/sync_vendor.py` → 跑各仓全套测试。
- 发现漂移以本仓为准回写；产品仓有守护测试（wss `tests/test_vendor_core.py`、pv-calc `src/test_vendor_core.py`，均含「逐字节一致」校验）。

## 4. 环境与命令

- 项目内 `.venv/`（Python 3.13）。测试：`.venv\Scripts\python.exe -m pytest -q`
- 行宽 120；提交前 `ruff check src tests`（规则集固定在 `pyproject.toml`，避免 ruff 版本漂移）
- 版本号：`pyproject.toml` 的 `version` 与 `src/powerpath_core/__init__.py` 的 `__version__` **必须一致**。
- 当前 **0.2.0**，**不做 PyPI 发布**，以本地 editable / vendor 方式接入。

## 5. 公式可追溯（硬性）

- 新增或修改任一函数 ⇒ 同步 `CONTRACT.md`（函数级契约表）与 `tests/`，三者必须对得上。
- 破坏性变更（改函数签名 / 口径）⇒ 升 minor，并在 `CONTRACT.md` 记录迁移说明。

## 6. 与通用规范的差异

- 测试较快，AI **可以**自跑 `pytest -q` / `ruff` 自检；核心口径判定由用户拍板。
- 本仓**没有**物理模型 / 融资 / 单位假设，无需遵守「合成数据免责」「求解器降级」等条款——但接入方若提出「加个带单位假设的函数」，一律拒绝，留各仓适配层。
