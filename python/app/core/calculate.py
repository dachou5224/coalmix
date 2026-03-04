"""
核心配煤计算工具（对应原 CalculateUtils.java）
无数据库模式，纯计算逻辑
"""

from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from itertools import combinations
from typing import Optional, Union, Any, Dict, List


Number = Union[Decimal, float, int]


def _scale(value: float, places: int = 2) -> Optional[Decimal]:
    """保留指定小数位，四舍五入"""
    try:
        return Decimal(str(value)).quantize(
            Decimal("0." + "0" * places), rounding=ROUND_HALF_UP
        )
    except (InvalidOperation, TypeError):
        return None


def check_decimal_not_null(value: Any) -> bool:
    """检查数字非空且大于0"""
    if value is None:
        return False
    try:
        return Decimal(str(value)) > Decimal("0")
    except (InvalidOperation, TypeError):
        return False


def check_decimal_null(value: Any) -> bool:
    return not check_decimal_not_null(value)


def calculate_2_blend(
    element1: Optional[Number],
    ratio1: Number,
    element2: Optional[Number],
    ratio2: Number,
) -> Optional[Decimal]:
    """
    二元加权混合计算，保留 2 位小数
    """
    if element1 is None or element2 is None:
        return None
    e1, r1 = Decimal(str(element1)), Decimal(str(ratio1))
    e2, r2 = Decimal(str(element2)), Decimal(str(ratio2))
    return _scale(float(e1 * r1 + e2 * r2))


def calculate_3_blend(
    element1: Optional[Number],
    ratio1: Number,
    element2: Optional[Number],
    ratio2: Number,
    element3: Optional[Number],
    ratio3: Number,
) -> Optional[Decimal]:
    """
    三元加权混合计算，保留 2 位小数
    """
    if element1 is None or element2 is None or element3 is None:
        return None
    e1, r1 = Decimal(str(element1)), Decimal(str(ratio1))
    e2, r2 = Decimal(str(element2)), Decimal(str(ratio2))
    e3, r3 = Decimal(str(element3)), Decimal(str(ratio3))
    return _scale(float(e1 * r1 + e2 * r2 + e3 * r3))


def blend_coals(coals: List[Dict[str, Any]], ratios: List[float]) -> Dict[str, Any]:
    """
    通用多煤种加权混合，返回混合后的所有煤质指标。

    - coals: 每个 dict 包含煤质字段（字段值为数字或 None）
    - ratios: 对应配比（总和应为1，以百分比传入则自动归一化）
    """
    if not coals or len(coals) != len(ratios):
        raise ValueError("coals 和 ratios 数量不一致")

    # 自动归一化
    total = sum(ratios)
    if total <= 0:
        raise ValueError("配比之和必须大于0")
    norm = [r / total for r in ratios]

    # 收集所有字段
    all_keys = set()
    for coal in coals:
        all_keys.update(coal.keys())

    result: Dict[str, Any] = {}
    for key in all_keys:
        values = [coal.get(key) for coal in coals]
        # 跳过非数字字段（如名称、类型等）
        try:
            numeric_vals = [float(v) if v is not None else None for v in values]
        except (TypeError, ValueError):
            result[key] = values[0]  # 非数字字段取第一个
            continue

        if any(v is None for v in numeric_vals):
            result[key] = None
        else:
            weighted = sum(v * r for v, r in zip(numeric_vals, norm))
            scaled = _scale(weighted)
            result[key] = float(scaled) if scaled is not None else None

    return result


_100 = Decimal("100")


def change_ad_to_ar(decimal_val, mt, mad) -> Optional[Decimal]:
    """
    ad → ar
    公式：ad × (100 - Mt) / (100 - Mad)
    """
    if not all(check_decimal_not_null(v) for v in [decimal_val, mt, mad]):
        return None
    d = Decimal(str(decimal_val))
    return _scale(
        float(d * (_100 - Decimal(str(mt))) / (_100 - Decimal(str(mad))))
    )


def change_ad_to_daf(decimal_val, mad, ad) -> Optional[Decimal]:
    """
    ad → daf
    公式：ad × 100 / (100 - Mad - Ad)
    """
    if not all(check_decimal_not_null(v) for v in [decimal_val, mad, ad]):
        return None
    d = Decimal(str(decimal_val))
    divisor = _100 - Decimal(str(mad)) - Decimal(str(ad))
    if divisor <= 0:
        return None
    return _scale(float(d * _100 / divisor))


def change_daf_to_ad(decimal_val, mad, ad) -> Optional[Decimal]:
    """
    daf → ad
    公式：daf × (100 - Mad - Ad) / 100
    """
    if not all(check_decimal_not_null(v) for v in [decimal_val, mad, ad]):
        return None
    d = Decimal(str(decimal_val))
    return _scale(
        float(d * (_100 - Decimal(str(mad)) - Decimal(str(ad))) / _100)
    )


def change_ad_to_d(decimal_val, mad) -> Optional[Decimal]:
    """
    ad → d
    公式：ad × 100 / (100 - Mad)
    """
    if not all(check_decimal_not_null(v) for v in [decimal_val, mad]):
        return None
    d = Decimal(str(decimal_val))
    divisor = _100 - Decimal(str(mad))
    if divisor <= 0:
        return None
    return _scale(float(d * _100 / divisor))


def change_d_to_ad(decimal_val, mad) -> Optional[Decimal]:
    """
    d → ad
    公式：d × (100 - Mad) / 100
    """
    if not all(check_decimal_not_null(v) for v in [decimal_val, mad]):
        return None
    d = Decimal(str(decimal_val))
    return _scale(float(d * (_100 - Decimal(str(mad))) / _100))


def combination_select(coal_list: List[Any], n: int) -> List[List[Any]]:
    """从 coal_list 中选出所有 n 种组合（用于智能配煤）"""
    return [list(combo) for combo in combinations(coal_list, n)]

