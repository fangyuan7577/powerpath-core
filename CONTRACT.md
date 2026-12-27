# powerpath-core · 口径契约（CONTRACT）

本文件把「内核提供什么、调用方必须自己做什么」写死，避免各仓接入时口径跑偏。

## 1. 现金流数组约定

- `cashflows[0]` = **year0 投资**（负数表示投入），`cashflows[1..n]` = 运营年净现金流。
- 内核所有函数都按此约定，不做「投资单列 + 净收益列表」的拆分——那是适配层的事。

## 2. 折现约定

- `rate` 为小数（0.07 = 7%）；`rate <= -1` 视为非法，内核**抛 ValueError**（不是返回 None）。
- 折现因子 `(1+rate)^t`，`t=0` 的投资折现因子为 1（即投资不折现）。
- 与 wss `_npv` / `pv-calc npv` / `wss lcoe` / `pv-calc lcoe` 的折现口径**一致**（逐函数已对照验证）。

## 3. 函数级契约

| 函数 | 输入 | 输出 | 边界行为 |
|---|---|---|---|
| `npv(cashflows, rate)` | 含 year0 的现金流数组 | float | `rate<=-1` 抛 ValueError；**空数组抛 ValueError** |
| `payback(cashflows)` | 含 year0 的现金流数组 | float（年） | 未回本返回 `inf`；**空数组抛 ValueError** |
| `discounted_payback(cashflows, rate)` | 含 year0 的现金流数组 | float（年） | 未回本 `inf`；`rate<=-1` 抛 ValueError；**空数组抛 ValueError** |
| `lcoe(capex, opex_yearly, energy_kwh_yearly, rate)` | capex（year0，不折现）+ 逐年 opex + 逐年 kWh | float（元/kWh） | 折现发电量<=0 → `inf`；`rate<=-1` 抛 ValueError；**空发电量序列抛 ValueError** |
| `cumulative_cashflow(cashflows)` | 含 year0 的现金流数组 | ndarray | **空数组抛 ValueError** |
| `irr_bisection(cashflows)` | 含 year0 的现金流数组 | float | 同号/无变号 → `nan`；**空数组抛 ValueError** |

> **空输入口径（2026-12-27 硬化）**：所有财务原语对「长度 0 的现金流/发电量」一律**显式抛 ValueError**，不再静默返回 `0.0` / `inf` / `nan`。理由：空输入属调用方错误，静默值会污染结果且无法追溯。适配层若可能收到空输入，需先做非空检查或 `try/except ValueError` 兜底（见 §4）。

## 4. 调用方（适配层）必须自己做的事

1. **单位换算**：如 wss 的 MWh→kWh 用 `units.mwh_to_kwh`；pv-calc 若 kW/kWh 则无需换算。
2. **opex 年增长展开**：如 pv-calc 的 `opex_growth_pct` 要自己展开成逐年 `opex_yearly` 序列再传给 `lcoe`。
3. **哨兵映射**：内核返回 `inf` / 抛 ValueError 的地方，适配层按各自约定映射（如 pv-calc 把 `inf`→`None`、非法 rate→`None`）。
4. **空输入兜底**：适配层若可能传入空现金流/空发电量，须先做非空检查（或 `try/except ValueError`）再调用内核——内核空输入一律抛 ValueError。
5. **保持公开签名与返回值不变**：接入方对内委托内核，对外 API 一个字段都不改。

## 5. 何时该扩展内核

只有当「多仓确实都要用、且是纯数学、无单位假设」时才加入内核。任何带业务分支、单位假设、融资口径的东西，一律留在各仓。

## 6. 版本策略

- 当前 `0.1.0`，不做 PyPI 发布；接入用 **git 安装**（`pip install "powerpath-core @ git+https://github.com/fangyuan7577/powerpath-core@v0.1.0"`）、本地 editable（`pip install -e ../powerpath-core`）或 vendor。
- 破坏性变更（改函数签名/口径）→ 升 minor，并在本文件记录迁移说明。

## 7. vendor 规则（唯一源）

**以本仓库 tag `v0.1.0` 所指提交为唯一源**，产品仓不得单独改动 vendor 副本。

| 接入仓 | vendor 位置 | 方式 |
|---|---|---|
| wss-capopt | `wss_capopt/_vendor/powerpath_core/` | 独立命名空间；`metrics.py` 优先外部 editable、缺失回退 vendor |
| pv-calc | `src/powerpath_core/` | 顶层包名（PyInstaller exe 自包含，唯一来源，无外部回退） |

- **同步内容**：`finance.py` / `units.py` / `__init__.py` 三份 `.py` 逐字节一致；`LICENSE` 来自本仓库根。
- **同步命令**：core 根执行 `python scripts/sync_vendor.py`（复制 + 逐字节校验 + 生成各仓 `VENDORED.sha256`）；`--check` 只校验不复制。
- **同步流程**：改 core → 升版本 + tag → `python scripts/sync_vendor.py` → 跑各仓全套测试。
- **守护**：wss 有 `tests/test_vendor_core.py`（外部 vs vendor 逐值等价）；pv-calc 有 `src/test_vendor_core.py`（vendor 冒烟 + 委托等价 + 哨兵）。
- **禁止**：产品仓单独改 vendor 副本的任何实现；发现漂移以本仓为准回写。
