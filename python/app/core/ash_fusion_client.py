import os
from typing import List, Dict, Optional

import httpx

from app.models import CoalQuality

ASH_FUSION_URL = os.getenv("ASH_FUSION_URL", "")
ASH_FUSION_MODEL_DEFAULT = os.getenv("ASH_FUSION_MODEL", "")
ASH_FUSION_MODE = os.getenv("ASH_FUSION_MODE", "").strip().lower()


def build_ash_fusion_features(coal: CoalQuality) -> List[float]:
    """
    按照 Java PythonUtil.delivery 中的顺序，构造灰熔点模型所需特征向量。

    顺序（10 个特征）：
    1. SiO2
    2. Al2O3
    3. Fe2O3
    4. CaO
    5. MgO
    6. SO3
    7. TiO2
    8. K2O
    9. Na2O
    10. P2O5
    """
    fields = [
        ("sio2", "SiO2"),
        ("al2o3", "Al2O3"),
        ("fe2o3", "Fe2O3"),
        ("cao", "CaO"),
        ("mgo", "MgO"),
        ("so3", "SO3"),
        ("tio2", "TiO2"),
        ("k2o", "K2O"),
        ("na2o", "Na2O"),
        ("p2o5", "P2O5"),
    ]

    data: List[float] = []
    for attr, label in fields:
        value = getattr(coal, attr)
        if value is None:
            raise ValueError(f"灰熔点预测所需灰成分字段 {label} 不能为空")
        data.append(float(value))

    return data


def _use_local_ash_fusion() -> bool:
    """是否使用内嵌灰熔点模型（本地模式）。"""
    return ASH_FUSION_MODE == "local" or not ASH_FUSION_URL


def is_ash_fusion_available() -> bool:
    """灰熔点功能是否可用（本地或远程任一可用即 True）。"""
    if ASH_FUSION_URL:
        return True
    return ASH_FUSION_MODE != "remote"


def call_ash_fusion_service(
    features: List[float],
    model: Optional[str] = None,
    timeout: float = 120.0,
) -> Dict[str, float]:
    """
    调用灰熔点预测：本地模式（内嵌模型）或远程模式（ASH_FUSION_URL）。

    本地模式：ASH_FUSION_MODE=local 或未配置 ASH_FUSION_URL 时，进程内调用内嵌模型。
    远程模式：向 ASH_FUSION_URL 发 POST，请求体 {"data": [[...]], "model": "xxx"}，
    响应期望 [[ft, dt, st, ht], ...]。
    """
    effective_model = model or ASH_FUSION_MODEL_DEFAULT or "SVR"

    if _use_local_ash_fusion():
        from app.core.ash_fusion_internal import predict_ash_fusion

        rows = predict_ash_fusion(data=[features], model=effective_model)
        if not rows:
            raise ValueError("灰熔点内嵌模型未返回结果")
        first = rows[0]
        return {
            "ft": first[0],
            "dt": first[1],
            "st": first[2],
            "ht": first[3],
            "model": effective_model,
        }

    if not ASH_FUSION_URL:
        raise RuntimeError("ASH_FUSION_URL 未配置，且未启用本地灰熔点模式（ASH_FUSION_MODE=local）")

    payload: Dict[str, object] = {"data": [features], "model": effective_model}
    with httpx.Client(timeout=timeout) as client:
        resp = client.post(ASH_FUSION_URL, json=payload)
        resp.raise_for_status()
        result = resp.json()

    try:
        first = result[0]
        ft = float(first[0])
        dt = float(first[1])
        st = float(first[2])
        ht = float(first[3])
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"灰熔点模型返回格式不符合预期: {result}") from exc

    return {
        "ft": ft,
        "dt": dt,
        "st": st,
        "ht": ht,
        "model": effective_model,
    }

