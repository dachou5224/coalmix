"""
灰熔点进程内预测入口。
将 DeliveryService2 的 repr(res) 返回值解析为 list[list[float]]，供 ash_fusion_client 使用。
"""
import ast
from typing import List

from app.core.ash_fusion import DeliveryService


def predict_ash_fusion(data: List[List[float]], model: str = "SVR") -> List[List[float]]:
    """
    使用内嵌模型预测灰熔点 FT/DT/ST/HT。

    :param data: 每行为 10 个灰成分特征 [SiO2, Al2O3, Fe2O3, CaO, MgO, SO3, TiO2, K2O, Na2O, P2O5]
    :param model: 模型名，如 SVR, KNNR, XGBR, RFR
    :return: 每行为 [ft, dt, st, ht] 的列表，数值为 float
    :raises FileNotFoundError: 模型文件缺失
    :raises ValueError: 返回格式无法解析
    """
    inputs = {"data": data, "model": model}
    raw = DeliveryService.calculate(inputs)
    try:
        parsed = ast.literal_eval(raw)
    except (ValueError, SyntaxError) as e:
        raise ValueError(f"灰熔点模型返回无法解析: {raw!r}") from e
    if not isinstance(parsed, list):
        raise ValueError(f"灰熔点模型返回非列表: {type(parsed)}")
    result: List[List[float]] = []
    for row in parsed:
        if not isinstance(row, (list, tuple)) or len(row) != 4:
            raise ValueError(f"灰熔点单行格式错误: {row}")
        result.append([float(x) for x in row])
    return result
