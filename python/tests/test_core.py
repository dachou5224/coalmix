"""
核心计算与分析单元测试

从 @coalmix/files (1)/test_core.py 迁移并适配到当前结构：
- 使用 app.core.calculate 作为核心算法模块
- 使用 app.analyse.calc_box_plots 进行箱线图测试

可以用 pytest 直接运行，也可以 python tests/test_core.py 手工执行。
"""

from decimal import Decimal

from app.core.calculate import (
    calculate_2_blend,
    calculate_3_blend,
    blend_coals,
    change_ad_to_ar,
    change_ad_to_daf,
    change_daf_to_ad,
    change_ad_to_d,
    change_d_to_ad,
    combination_select,
)
from app.analyse import calc_box_plots


def test_2blend():
    result = calculate_2_blend(65.3, 0.6, 60.0, 0.4)
    assert result == Decimal("63.18"), f"Got {result}"


def test_3blend():
    result = calculate_3_blend(10.0, 0.5, 8.0, 0.3, 6.0, 0.2)
    expected = round(10.0 * 0.5 + 8.0 * 0.3 + 6.0 * 0.2, 2)
    assert float(result) == expected, f"Got {result}"


def test_blend_coals():
    coals = [
        {"mad": 8.5, "ad": 10.2, "coal_name": "煤A"},
        {"mad": 6.0, "ad": 15.0, "coal_name": "煤B"},
    ]
    result = blend_coals(coals, [60, 40])
    expected_mad = round(8.5 * 0.6 + 6.0 * 0.4, 2)
    assert result["mad"] == expected_mad, f"Got {result['mad']}"


def test_ad_to_ar():
    # ad=35.6, mt=11.0, mad=8.5  → 35.6*(100-11)/(100-8.5)
    result = change_ad_to_ar(35.6, 11.0, 8.5)
    expected = round(35.6 * (100 - 11) / (100 - 8.5), 2)
    assert float(result) == expected, f"Got {result}"


def test_ad_to_daf():
    result = change_ad_to_daf(35.6, 8.5, 10.2)
    expected = round(35.6 * 100 / (100 - 8.5 - 10.2), 2)
    assert float(result) == expected


def test_daf_to_ad():
    result = change_daf_to_ad(44.0, 8.5, 10.2)
    expected = round(44.0 * (100 - 8.5 - 10.2) / 100, 2)
    assert float(result) == expected


def test_ad_to_d():
    result = change_ad_to_d(35.6, 8.5)
    expected = round(35.6 * 100 / (100 - 8.5), 2)
    assert float(result) == expected


def test_d_to_ad():
    result = change_d_to_ad(38.9, 8.5)
    expected = round(38.9 * (100 - 8.5) / 100, 2)
    assert float(result) == expected


def test_combination_select():
    coals = ["A", "B", "C", "D"]
    combos = combination_select(coals, 2)
    assert len(combos) == 6  # C(4,2) = 6
    assert ["A", "B"] in combos


def test_boxplot():
    data = [2, 4, 6, 8, 10, 12, 100]  # 100是异常值
    bp = calc_box_plots(data)
    assert bp.median == 8.0
    assert 100 in bp.outliers
    assert bp.iqr > 0


def test_null_handling():
    assert calculate_2_blend(None, 0.5, 10.0, 0.5) is None
    assert change_ad_to_ar(None, 11.0, 8.5) is None
    assert change_ad_to_daf(35.6, None, 10.2) is None


if __name__ == "__main__":
    tests = [
        test_2blend,
        test_3blend,
        test_blend_coals,
        test_ad_to_ar,
        test_ad_to_daf,
        test_daf_to_ad,
        test_ad_to_d,
        test_d_to_ad,
        test_combination_select,
        test_boxplot,
        test_null_handling,
    ]
    passed = 0
    for t in tests:
        try:
            t()
            print(f"  ✅ {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  ❌ {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} passed")

