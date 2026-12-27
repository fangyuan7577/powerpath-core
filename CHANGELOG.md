# Changelog

本文件记录 powerpath-core 的各版本变更。破坏性/口径变更见「口径变更」标注，接入方需留意并同步 vendor。

## [0.2.0] - 2026-12-27

### 口径变更（需接入方留意）

- **空输入口径硬化**：`npv` / `payback` / `discounted_payback` / `lcoe` / `cumulative_cashflow` / `irr_bisection` 对空数组从「静默返回 0.0 / inf / nan」改为**显式抛 ValueError**。正常路径、签名、返回值不变；接入方适配层已兜底，全套测试验证不受影响。

### 工程化

- 新增 `scripts/sync_vendor.py`：一键同步 vendor + 逐字节校验 + 生成 `VENDORED.sha256`（支持 `--check`）。
- 新增 `scripts/release.py`：半自动发版辅助。
- 产品仓 vendor 增加 `VENDORED.sha256` + 逐字节守护测试。
- 支持 git 安装方式。

### 文档

- 新增 `AGENTS.md`、`CONTRIBUTING.md`、issue/PR 模板。
- `CONTRACT.md` 补齐空输入口径与 vendor 同步命令。

## [0.1.0] - 2026-12-27（初始版本）

- 纯 Python + numpy 财务原语：`npv` / `payback` / `discounted_payback` / `lcoe` / `cumulative_cashflow` / `irr_bisection` / `units`。
- 定位：纯数学、无单位假设；不做 PyPI 发布，以本地 editable / vendor 方式接入。
