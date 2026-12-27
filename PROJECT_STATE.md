# PROJECT_STATE — 项目当前状态（交接用）

> 初始化于自动改进循环启动时。**易腐烂字段（HEAD / 用例数 / 版本）每轮前用命令重新核对。**
> 核对命令：`git log --oneline -1`、`python -m pytest -q`

## 1. 项目定位

**powerpath-core —— PowerPath 家族共享财务口径内核。**
纯 Python + numpy 的财务原语库，供 wss-capopt / pv-calc 等接入仓通过各自薄适配层复用，避免口径各写一份、各自漂移。
**定位钉死为「纯数学、无单位假设」的财务内核，不收物理模型 / UI / 融资**。

## 2. 当前状态

| 项 | 值 |
|---|---|
| 版本 | `0.1.0`（`pyproject.toml` 的 `[project].version` 与 `src/powerpath_core/__init__.py::__version__` 应一致） |
| 分支 | `main` |
| 测试 | 21 个 `def test_`，`pytest -q` 全绿（2026-12-27 实测 21 passed） |
| 环境 | 项目内 `.venv/`（`pip install -e ".[dev]"`）；运行依赖 numpy>=1.26 |
| 构建 | `python -m build --wheel` 可产出 `powerpath_core-<ver>-py3-none-any.whl` |
| CI | 无 |
| 发布 | 不做 PyPI；接入方用本地 editable / vendor |
| 基线自检 | `python -m compileall -q src` 通过；中文文件无 `\ufffd` |

## 3. 口径 / 接口（详见 CONTRACT.md）

- 现金流 `cashflows[0]` = year0 投资，其后为运营年净现金流。
- `rate` 为小数；`rate <= -1` 抛 ValueError（不是返回 None）。
- 折现因子 `(1+rate)^t`，t=0 的投资折现因子=1（投资不折现）。
- 单位换算、opex 增长展开、None/inf 哨兵映射 **全部由接入方适配层负责**，内核不做。

## 4. 目录 / 关键文件

```
pyproject.toml            包元数据、依赖、pytest/ruff 配置
README.md                 收什么/不收什么/为什么 IRR 不统一/税盾为何不进 pv-calc
CONTRACT.md               口径契约：现金流/折现约定、函数级契约、适配层职责
src/powerpath_core/
  __init__.py             对外导出 + __version__
  finance.py              npv / payback / discounted_payback / lcoe / cumulative_cashflow / irr_bisection
  units.py                mw_to_kw / kw_to_mw / mwh_to_kwh / kwh_to_mwh
tests/
  test_finance.py         已知算例 + 等价性 + 边界
  test_units.py           单位往返
```

## 5. 接入方状态（本仓不直接改它们）

| 仓库 | 状态 |
|---|---|
| wss-capopt | ✅ 已接入 0.1.0：`metrics._npv/payback/discounted_payback/lcoe` 委托本仓，公开签名/返回值不变 |
| pv-calc | ⏸ 未接（计划 vendor 进 src/，以「452 测试逐值不变」为硬门槛） |
| scada-platform | ⏸ 不接（无财务口径） |

## 6. 自动改进循环结果

（尚无。每轮在此追加：日期、选中的改进包、用例数变化、备注。）

## 7. 待办 / 可继续方向

- 补边界算例：超长年限、超大 capex、折现率接近 -1、空/单元素数组。
- 非法输入行为统一（空数组、长度 0、类型错误的显式约定）。
- 与接入方旧实现的交叉等价测试（不反向依赖接入方代码，用固定算例比对）。
- pyproject 元数据完善（classifiers、urls）。

## 8. 给接手者的第一句话

```bash
cd powerpath-core
python -m venv .venv && .venv\Scripts\activate
pip install -e ".[dev]"
python -m pytest -q        # 应为 21 passed
```
