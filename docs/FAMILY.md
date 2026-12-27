# PowerPath 家族导航

> 新能源项目「规划 → 售前 → 运维」全生命周期的三个产品，共用一个财务口径内核。
> 本页仅作导航与索引，不改变各仓库的代码与发布。

## 家族成员

| 阶段 | 产品 | 仓库 | 当前版本 | 定位 |
|---|---|---|---|---|
| ① 规划 | **PowerPath Plan** | [wss-capopt](https://github.com/fangyuan7577/wss-capopt) | 1.1.0 | 风光储容量规划与运行优化（建多大） |
| ② 售前 | **PowerPath Appraise** | [pv-calc](https://github.com/fangyuan7577/pv-calc) | 4.2.0 | 光伏项目收益测算（划不划算） |
| ③ 运维 | **PowerPath Operate** | [scada-platform](https://github.com/fangyuan7577/scada-platform) | 0.1.36 | 场站性能评估与异常诊断（跑得好不好） |
| 共享内核 | **powerpath-core** | [powerpath-core](https://github.com/fangyuan7577/powerpath-core) | 0.2.0 | **共享财务口径内核**（NPV/回收期/LCOE/累计现金流 + 单位换算） |

## 数据链

```
① Plan（建多大） ──容量/年发电量/投资估算──▶ ② Appraise（划不划算）
        ▲                                              │
        │                                   承诺 PR/利用小时 = 考核基线
        │                                              ▼
        └──────── 实测反哺 ◀──────────────── ③ Operate（跑得好不好）
```

## 共享财务口径内核 · powerpath-core

仓库：<https://github.com/fangyuan7577/powerpath-core>（tag `v0.2.0`）

- **收**：`npv / payback / discounted_payback / lcoe / cumulative_cashflow` + `units`（MW↔kW、MWh↔kWh）。
- **不收**：物理模型、UI/编排、融资/债务/完整税盾。
- **两家口径差异的处理**：
  - **IRR 不统一**：`powerpath-core` 只提供二分法 `irr_bisection` 作参考；`pv-calc` 保留 `numpy_financial.irr`（多解/边界数值可能不同，不强切）。
  - **税盾/折旧不进 pv-calc 适配层**：`pv-calc` 是税前/全自有售前口径，避免把融资假设偷偷塞进售前估算。
- **单位换算 / opex 增长展开 / None·inf 哨兵映射**：全部放各仓适配层，内核只吃"已统一"的数组。

### 接入状态

| 仓库 | 状态 | 方式 |
|---|---|---|
| `wss-capopt` | ✅ **已接入**（core 0.2.0） | `metrics._npv/payback/discounted_payback/lcoe` 委托 core；**优先外部 editable、缺失回退 vendor 副本**（`_vendor/powerpath_core`，与 core 逐字节一致）；公开签名/返回值不变 |
| `pv-calc` | ✅ **已接入**（core 0.2.0） | `calculator.npv/static_payback/dynamic_payback/lcoe/cumulative_cashflow` 委托 core；vendor 顶层包 `src/powerpath_core/`（exe 自包含唯一来源，逐字节一致）；`calculate_irr` 保留 `npf.irr`；456 测试逐值不变 |
| `scada-platform` | ⏸ 不接 | 无财务口径（只有 PR/容量因子等运行指标），结构上无此层可共享 |

### vendor 规则

- **唯一源** = `powerpath-core` v0.2.0（tag 所指提交）。
- wss 与（若接）pv-calc 的 `vendor` 副本 **逐字节一致**；由等价性测试守护，**禁止产品仓单独改 vendor**。
- 更新流程：改 core → 升版本 → 同步各仓 vendor → 跑各仓测试。

## 各仓质量基线（2026-12-27）

| 仓库 | 测试 | CI | 最新 tag |
|---|---|---|---|
| wss-capopt | 217 passed + 1 skipped | ✅ CI + Release | v1.1.0 |
| pv-calc | 456 passed | ✅ Test & Build Windows EXE | v4.2 |
| scada-platform | 343 passed + 1 skipped | ✅ CI | v0.1.36 |
| powerpath-core | 38 passed | ✅ CI | v0.2.0 |

## 相关文档

- powerpath-core 口径契约：[CONTRACT.md](https://github.com/fangyuan7577/powerpath-core/blob/main/CONTRACT.md)
- powerpath-core 变更记录：[CHANGELOG.md](https://github.com/fangyuan7577/powerpath-core/blob/main/CHANGELOG.md)

## 边界提醒

三仓**不合并、不互相 import**（除各自显式依赖 `powerpath-core` 这一共享内核外）。仓库名、Python 包名、已发布 tag/Release 一律不改。
