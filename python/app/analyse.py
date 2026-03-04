"""
可视化分析工具
移植自 Java AnalyseUtil.java 的箱线图逻辑
"""

from dataclasses import dataclass, field
from typing import Optional, List
import statistics


@dataclass
class BoxPlot:
    q1: Optional[float] = None
    q3: Optional[float] = None
    iqr: Optional[float] = None
    upper_fence: Optional[float] = None
    lower_fence: Optional[float] = None
    median: Optional[float] = None
    mean: Optional[float] = None
    outliers: List[float] = field(default_factory=list)


def _percentile(data: List[float], p: float) -> float:
    """计算百分位数（线性插值）"""
    n = len(data)
    sorted_data = sorted(data)
    index = (p / 100) * (n - 1)
    lower = int(index)
    upper = lower + 1
    if upper >= n:
        return sorted_data[lower]
    frac = index - lower
    return sorted_data[lower] * (1 - frac) + sorted_data[upper] * frac


def calc_box_plots(data: List[float]) -> BoxPlot:
    """
    计算箱线图特征值
    返回 Q1, Q3, IQR, 上围栏, 下围栏, 中位数, 均值, 异常值
    """
    box = BoxPlot()
    if not data:
        return box

    clean = [x for x in data if x is not None]
    if not clean:
        return box

    q1 = _percentile(clean, 25)
    q3 = _percentile(clean, 75)
    iqr = q3 - q1
    upper_fence = q3 + 1.5 * iqr
    lower_fence = q1 - 1.5 * iqr

    box.q1 = round(q1, 2)
    box.q3 = round(q3, 2)
    box.iqr = round(iqr, 2)
    box.upper_fence = round(upper_fence, 2)
    box.lower_fence = round(lower_fence, 2)
    box.median = round(statistics.median(clean), 2)
    box.mean = round(statistics.mean(clean), 2)
    box.outliers = [x for x in clean if x < lower_fence or x > upper_fence]

    return box

