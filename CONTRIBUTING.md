# 贡献指南（Contributing）

感谢关注「PowerPath 共享财务口径内核」。本仓库定位为 PowerPath 家族的**纯数学财务原语内核**，只收「纯数学、无单位假设」的财务函数，供 wss-capopt / pv-calc 等仓库通过薄适配层复用。

## 开发环境

```bash
git clone https://github.com/fangyuan7577/powerpath-core.git
cd powerpath-core
python -m venv .venv
.venv\Scripts\activate            # Windows；Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

## 运行与测试

```bash
pytest -q
```

> 依赖仅 `numpy>=1.26`（运行）；`pytest` 仅开发期需要。

## 目录结构

| 路径 | 说明 |
|---|---|
| `src/powerpath_core/finance.py` | 财务原语（NPV / 回收期 / LCOE / IRR 二分法） |
| `src/powerpath_core/units.py` | 单位换算原语（MW↔kW、MWh↔kWh） |
| `CONTRACT.md` | 口径契约：内核提供什么、调用方必须自己做什么 |
| `tests/` | 单元测试 |

## 代码规范

- 本仓库**只收纯数学、无单位假设**的函数。任何带业务分支、单位假设、融资口径、UI / 编排 / CLI 的东西一律留在各仓。
- 现金流数组约定：`cashflows[0]` 为 year0 投资（负），`cashflows[1..n]` 为运营年净现金流。
- 新增或修改任一函数后，请同步更新 `CONTRACT.md` 与对应测试；三者必须对得上。
- 破坏性变更（改函数签名 / 口径）→ 升 minor，并在 `CONTRACT.md` 记录迁移说明。

## 提交与发版

- 提交信息建议用约定式前缀：`feat:` / `fix:` / `docs:` / `test:` / `chore:` / `ci:`。
- 版本策略：当前 `0.2.0`，不做 PyPI 发布，以本地 editable / vendor 方式接入（详见 `CONTRACT.md` §6）。

## 报告问题

请使用 Issue 模板，附上：复现代码、期望输出与实际输出、`numpy` 版本、是否涉及某个具体函数的口径。
