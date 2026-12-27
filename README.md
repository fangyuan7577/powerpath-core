# powerpath-core · PowerPath 共享财务口径内核

> 🧭 PowerPath 家族（规划 / 售前 / 运维 + 共享内核）导航见 [docs/FAMILY.md](docs/FAMILY.md)。

[![CI](https://github.com/fangyuan7577/powerpath-core/actions/workflows/ci.yml/badge.svg)](https://github.com/fangyuan7577/powerpath-core/actions)

> 纯 Python + numpy 的**财务口径内核**。只收「纯数学、无单位假设」的财务原语，
> 供 PowerPath 家族各仓（wss-capopt / pv-calc 等）通过**各自的薄适配层**复用，避免口径各写一份、各自漂移。
>
> 当前版本 **0.2.0**，**不做 PyPI 发布**，以本地 editable / vendor 方式接入。

## 这个包收什么、不收什么

### 收（纯数学，无单位假设）
- `npv(cashflows, rate)` —— 净现值
- `payback(cashflows)` —— 静态回收期
- `discounted_payback(cashflows, rate)` —— 动态（折现）回收期
- `lcoe(capex, opex_yearly, energy_kwh_yearly, rate)` —— 平准化度电成本
- `cumulative_cashflow(cashflows)` —— 累计现金流
- `irr_bisection(cashflows)` —— IRR 二分法（**仅参考/新代码可用**）
- `units`: `mw_to_kw / kw_to_mw / mwh_to_kwh / kwh_to_mwh`

### 不收
- **物理模型**（风光功率曲线、SOC、衰减、POA）——各仓粒度差异大，不进内核。
- **UI / 编排 / CLI**。
- **融资 / 债务 / 利息税盾 / 完整所得税**——各仓口径不同，各自保留。
- **单位换算（在函数内部）、opex 年增长展开、None/inf 哨兵映射**——这些**全部由各仓适配层负责**，内核只吃「已统一」的数组。

## 三条设计红线（为什么这样做）

### 1. 为什么 IRR 不统一？
- `pv-calc` 用 `numpy_financial.irr`（牛顿法，多解时取首个解）；`wss-capopt` 用二分法（无变号返回 NaN）。
- 单解项目两者数值一致，但**多解 / 边界项目可能不同**。`pv-calc` 已有 `irr_diagnostics` 多解诊断，切换到二分法会破坏其既有回归。
- 因此 **`powerpath-core` 只提供 `irr_bisection` 作参考实现 / 新代码可用，`pv-calc` 保留 `npf.irr`，不强切。**

### 2. 为什么税盾/折旧不默认进 pv-calc 适配层？
- `pv-calc` 是**税前、全自有资金**的售前估算口径（仅直线折旧 + 简化税盾）；`wss-capopt` 含债务杠杆、等额本息、利息税盾等完整融资口径。
- 把融资/完整税口径塞进 `pv-calc` 的适配层，会让「售前估算」在用户不知情时带上融资假设。
- 因此 **内核不统一税盾/融资**（仅可选保留纯直线折旧原语），各仓各管各的口径。

### 3. 为什么单位换算不放进内核？
- 同一套 NPV/LCOE 数学，`pv-calc` 用 kW/kWh，`wss-capopt` 用 MW/MWh。
- 内核只做纯数学（「已统一的数组进、结果出」），**单位换算放适配层**，避免内核背上单位假设、也不敢假设哪个仓用哪套单位。

## 快速开始

```bash
# 开发
python -m venv .venv
.venv\Scripts\activate            # Windows；Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"

# 测试
pytest -q

# 构建 wheel（本地）
pip install build
python -m build
```

> 依赖仅 `numpy>=1.26`（运行）；`pytest` 仅开发期需要。

## 用法示例

```python
from powerpath_core import npv, payback, lcoe, mw_to_kw, mwh_to_kwh

cf = [-1000.0, 300, 300, 300, 300, 300]     # year0 投资 + 运营年净现金流
print(npv(cf, 0.08))          # 净现值
print(payback(cf))            # 静态回收期（未回本为 inf）

# 适配层负责单位：wss 用 MWh，先把能量换成 kWh 再算 LCOE
energy_kwh = [mwh_to_kwh(e) for e in [2000]*25]
print(lcoe(capex=1e6, opex_yearly=2e4, energy_kwh_yearly=energy_kwh, rate=0.07))
```

## 契约与追溯

- 详细口径与适配边界见 [`CONTRACT.md`](CONTRACT.md)。
- 本包口径**与 wss-capopt / pv-calc 现有实现逐函数对照**，见工作区文档
  `文档/PowerPath/wss-vs-pvcalc-财务函数对照表.md`。

## 许可

MIT
