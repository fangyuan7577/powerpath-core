"""powerpath-core 财务原语测试：已知算例、等价性、边界。"""
import numpy as np
import pytest

from powerpath_core import (
    cumulative_cashflow,
    discounted_payback,
    irr_bisection,
    lcoe,
    npv,
    payback,
)


# ---------------- NPV ----------------
def test_npv_known_case():
    cf = [-1000.0, 400, 400, 400]
    # -1000 + 400/1.1 + 400/1.1^2 + 400/1.1^3
    expected = -1000 + 400 / 1.1 + 400 / 1.1**2 + 400 / 1.1**3
    assert npv(cf, 0.10) == pytest.approx(expected, rel=1e-12)


def test_npv_year0_not_discounted():
    # 单点现金流：year0 投资折现因子应为 1
    assert npv([-500.0], 0.5) == pytest.approx(-500.0)


def test_npv_invalid_rate_raises():
    with pytest.raises(ValueError):
        npv([-100.0, 50.0], -1.0)


# ---------------- 静态回收期 ----------------
def test_payback_known_case():
    cf = [-1000.0, 400, 400, 400]
    # 2 年后累计 800，第 3 年转正 => 2 + 200/400 = 2.5
    assert payback(cf) == pytest.approx(2.5, abs=1e-9)


def test_payback_never_returns_inf():
    assert payback([-1000.0, 100, 100]) == float("inf")


def test_payback_immediate_when_year0_nonnegative():
    assert payback([0.0, 100.0]) == 0.0


# ---------------- 动态回收期 ----------------
def test_discounted_payback_zero_rate_equals_static():
    cf = [-1000.0, 400, 400, 400]
    assert discounted_payback(cf, 0.0) == pytest.approx(payback(cf), abs=1e-9)


def test_discounted_payback_later_than_static_with_positive_rate():
    cf = [-1000.0, 300, 300, 300, 300, 300]
    assert discounted_payback(cf, 0.08) > payback(cf)


def test_discounted_payback_invalid_rate_raises():
    with pytest.raises(ValueError):
        discounted_payback([-100.0, 50.0], -1.0)


# ---------------- LCOE ----------------
def test_lcoe_equivalence_with_manual_formula():
    capex = 1e6
    opex = [2e4] * 25
    energy = [2000.0 * 1e3] * 25       # 2000 MWh -> kWh
    rate = 0.07
    t = np.arange(1, 26)
    manual = (capex + np.sum(np.array(opex) / (1 + rate) ** t)) / np.sum(
        np.array(energy) / (1 + rate) ** t
    )
    assert lcoe(capex, opex, energy, rate) == pytest.approx(manual, rel=1e-12)


def test_lcoe_positive():
    assert lcoe(1e6, 2e4, [2e6] * 25, 0.07) > 0


def test_lcoe_scalar_broadcast():
    # 标量 opex / 标量发电量可 broadcast 到年限
    v = lcoe(capex=1e6, opex_yearly=2e4, energy_kwh_yearly=[2e6] * 25, rate=0.07)
    assert v > 0


def test_lcoe_zero_energy_returns_inf():
    assert lcoe(1e6, 2e4, [0.0] * 25, 0.07) == float("inf")


def test_lcoe_invalid_rate_raises():
    with pytest.raises(ValueError):
        lcoe(1e6, 2e4, [2e6] * 25, -1.0)


# ---------------- 累计现金流 ----------------
def test_cumulative_cashflow():
    out = cumulative_cashflow([-1000.0, 400, 400, 400])
    assert list(out) == pytest.approx([-1000, -600, -200, 200])


# ---------------- IRR（参考实现） ----------------
def test_irr_bisection_known_case():
    cf = np.array([-1000.0, 300, 300, 300, 300, 300])
    assert irr_bisection(cf) == pytest.approx(0.1524, abs=1e-3)


def test_irr_bisection_no_sign_change_nan():
    assert np.isnan(irr_bisection([1.0, 2.0, 3.0]))


def test_irr_bisection_npv_zero_at_root():
    cf = np.array([-1000.0, 200, 300, 400, 500])
    r = irr_bisection(cf)
    assert npv(list(cf), r) == pytest.approx(0.0, abs=1e-4)


# ---------------- 空输入 / 非法输入口径硬化 ----------------
# 空输入不再静默返回 0.0/inf/nan，而是显式抛 ValueError（口径可追溯）。
# 各仓适配层会先做非空检查 / try-except 兜底，见 CONTRACT.md §4。

def test_npv_empty_raises():
    with pytest.raises(ValueError):
        npv([], 0.1)


def test_payback_empty_raises():
    with pytest.raises(ValueError):
        payback([])


def test_discounted_payback_empty_raises():
    with pytest.raises(ValueError):
        discounted_payback([], 0.1)


def test_lcoe_empty_energy_raises():
    with pytest.raises(ValueError):
        lcoe(100.0, 5.0, [], 0.07)


def test_cumulative_cashflow_empty_raises():
    with pytest.raises(ValueError):
        cumulative_cashflow([])


def test_irr_bisection_empty_raises():
    with pytest.raises(ValueError):
        irr_bisection([])


def test_npv_single_element_still_ok():
    # 非空单元素仍走正常路径（回归保护）
    assert npv([-500.0], 0.5) == pytest.approx(-500.0)
