"""powerpath-core 单位换算测试：正反往返与量级。"""
import pytest

from powerpath_core import kwh_to_mwh, kw_to_mw, mwh_to_kwh, mw_to_kw


def test_mw_kw_roundtrip():
    assert mw_to_kw(1.5) == pytest.approx(1500.0)
    assert kw_to_mw(1500.0) == pytest.approx(1.5)
    assert kw_to_mw(mw_to_kw(3.2)) == pytest.approx(3.2)


def test_mwh_kwh_roundtrip():
    assert mwh_to_kwh(2.0) == pytest.approx(2000.0)
    assert kwh_to_mwh(2000.0) == pytest.approx(2.0)
    assert kwh_to_mwh(mwh_to_kwh(7.7)) == pytest.approx(7.7)


def test_zero_and_negative():
    assert mw_to_kw(0.0) == 0.0
    assert mwh_to_kwh(-1.0) == pytest.approx(-1000.0)
