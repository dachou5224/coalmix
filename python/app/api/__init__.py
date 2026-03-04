"""
FastAPI 路由接口 (v1)

说明：
- 本模块聚合 v1 版本的业务接口，包括：
  - `/blend/calculate`  配煤加权计算（2~5种煤）
  - `/convert`          煤质基准换算（ad/ar/d/daf）
  - `/analyse/boxplot`  箱线图统计分析
  - `/gas/predict`      气化性能预测（代理外部模型）

这些路由会在 `app.main` 中以前缀 `/api/v1` 挂载。
"""

import os

import httpx
from fastapi import APIRouter, HTTPException

from app.models import (
    BlendRequest,
    BlendResponse,
    ConvertRequest,
    ConvertResponse,
    BoxPlotRequest,
    BoxPlotResponse,
    GasPredictRequest,
    GasPredictResponse,
    AshFusionPredictRequest,
    AshFusionPredictResponse,
    CoalQuality,
)
from app.core import calculate
from app.core.ash_fusion_client import (
    build_ash_fusion_features,
    call_ash_fusion_service,
    is_ash_fusion_available,
)
from app import analyse


router = APIRouter()

GAS_SERVICE_URL = os.getenv("GAS_SERVICE_URL", "")
ASH_FUSION_URL = os.getenv("ASH_FUSION_URL", "")


# ══════════════════════════════════════════
# 1. 配煤计算
# ══════════════════════════════════════════


@router.post(
    "/blend/calculate",
    response_model=BlendResponse,
    summary="配煤加权计算",
)
def blend_calculate(req: BlendRequest) -> BlendResponse:
    """
    传入 2~5 种煤及各自配比，返回加权混合后的煤质指标。
    配比会自动归一化（无需保证总和为100）。
    """
    coals = [item.coal.model_dump(exclude_none=False) for item in req.items]
    ratios = [item.ratio for item in req.items]
    coal_names = [
        item.coal.coal_name or f"煤{i + 1}"
        for i, item in enumerate(req.items)
    ]

    # 归一化配比（输出给前端查看）
    total = sum(ratios)
    norm_ratios = [round(r / total * 100, 2) for r in ratios]

    try:
        result_dict = calculate.blend_coals(coals, ratios)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    # 仅保留 CoalQuality 中定义的字段
    result = CoalQuality(
        **{
            k: v
            for k, v in result_dict.items()
            if k in CoalQuality.model_fields
        }
    )

    # 将结果中的名称统一视为“混合煤名称”，而不是第一个单煤名称
    if req.blend_name:
        result.coal_name = req.blend_name
    else:
        result.coal_name = "混合煤"

    # 可选：对混合煤进行灰熔点预测（本地或远程灰熔点可用且调用方显式开启）
    if is_ash_fusion_available() and req.enable_ash_fusion:
        try:
            features = build_ash_fusion_features(result)
            ash_result = call_ash_fusion_service(features)
            # 将预测得到的灰熔点温度写回混合煤结果
            result.ft = ash_result.get("ft")
            result.dt = ash_result.get("dt")
            result.st = ash_result.get("st")
            result.ht = ash_result.get("ht")
        except ValueError as exc:
            raise HTTPException(
                status_code=400, detail=f"灰熔点预测失败: {exc}"
            ) from exc
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=502, detail=f"灰熔点模型服务请求失败: {exc}"
            ) from exc

    return BlendResponse(
        blend_name=req.blend_name,
        ratios=norm_ratios,
        coal_names=coal_names,
        result=result,
    )


# ══════════════════════════════════════════
# 2. 基准换算
# ══════════════════════════════════════════

_VALID_CONVERSIONS = {
    ("ad", "ar"),
    ("ad", "daf"),
    ("ad", "d"),
    ("daf", "ad"),
    ("d", "ad"),
}


@router.post(
    "/convert",
    response_model=ConvertResponse,
    summary="煤质基准换算",
)
def convert_basis(req: ConvertRequest) -> ConvertResponse:
    """
    支持的换算：
    - ad → ar（需 mad、mt）
    - ad → daf（需 mad、ash_ad）
    - ad → d（需 mad）
    - daf → ad（需 mad、ash_ad）
    - d → ad（需 mad）
    """
    key = (req.from_basis, req.to_basis)
    if key not in _VALID_CONVERSIONS:
        supported = [f"{a}→{b}" for a, b in _VALID_CONVERSIONS]
        raise HTTPException(
            status_code=400,
            detail=(
                f"不支持的换算方向: {req.from_basis} → {req.to_basis}。"
                f"支持: {supported}"
            ),
        )

    result = None
    if key == ("ad", "ar"):
        result = calculate.change_ad_to_ar(req.value, req.mt, req.mad)
    elif key == ("ad", "daf"):
        result = calculate.change_ad_to_daf(req.value, req.mad, req.ash_ad)
    elif key == ("ad", "d"):
        result = calculate.change_ad_to_d(req.value, req.mad)
    elif key == ("daf", "ad"):
        result = calculate.change_daf_to_ad(req.value, req.mad, req.ash_ad)
    elif key == ("d", "ad"):
        result = calculate.change_d_to_ad(req.value, req.mad)

    return ConvertResponse(
        original_value=req.value,
        from_basis=req.from_basis,
        to_basis=req.to_basis,
        converted_value=float(result) if result is not None else None,
    )


# ══════════════════════════════════════════
# 3. 箱线图分析
# ══════════════════════════════════════════


@router.post(
    "/analyse/boxplot",
    response_model=BoxPlotResponse,
    summary="箱线图统计分析",
)
def analyse_boxplot(req: BoxPlotRequest) -> BoxPlotResponse:
    """计算数据集的 Q1、Q3、IQR、上下围栏、中位数、均值、异常值。"""
    bp = analyse.calc_box_plots(req.data)
    return BoxPlotResponse(
        field_name=req.field_name,
        q1=bp.q1,
        q3=bp.q3,
        iqr=bp.iqr,
        upper_fence=bp.upper_fence,
        lower_fence=bp.lower_fence,
        median=bp.median,
        mean=bp.mean,
        outliers=bp.outliers,
    )


# ══════════════════════════════════════════
# 4. 灰熔点温度预测（代理到外部 Python 服务）
# ══════════════════════════════════════════


@router.post(
    "/ashFusion/predict",
    response_model=AshFusionPredictResponse,
    summary="灰熔点温度预测",
)
def ash_fusion_predict(req: AshFusionPredictRequest) -> AshFusionPredictResponse:
    """
    灰熔点温度预测：本地内嵌模型或远程服务（ASH_FUSION_URL）。
    未配置 URL 且未启用本地模式（ASH_FUSION_MODE=local）时返回 503。
    可选设置 ASH_FUSION_MODEL 指定模型名称（如 SVR）。
    """
    if not is_ash_fusion_available():
        raise HTTPException(
            status_code=503,
            detail="灰熔点不可用：请设置 ASH_FUSION_URL 或 ASH_FUSION_MODE=local",
        )

    coal = req.coal
    try:
        features = build_ash_fusion_features(coal)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    model_name = req.model
    try:
        ash_result = call_ash_fusion_service(features, model_name)
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502, detail=f"灰熔点模型服务请求失败: {exc}"
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=502, detail=f"解析灰熔点模型结果失败: {exc}"
        ) from exc

    # 将预测结果写回 CoalQuality
    updated = coal.model_copy()
    updated.ft = ash_result.get("ft")
    updated.dt = ash_result.get("dt")
    updated.st = ash_result.get("st")
    updated.ht = ash_result.get("ht")

    return AshFusionPredictResponse(
        coal=updated,
        ft=ash_result.get("ft"),
        dt=ash_result.get("dt"),
        st=ash_result.get("st"),
        ht=ash_result.get("ht"),
        model=ash_result.get("model") or model_name,
    )


# ══════════════════════════════════════════
# 5. 气化性能预测（代理到外部 Python 服务）
# ══════════════════════════════════════════


@router.post(
    "/gas/predict",
    response_model=GasPredictResponse,
    summary="气化性能预测",
)
async def gas_predict(req: GasPredictRequest) -> GasPredictResponse:
    """
    调用外部气化预测模型服务。
    需要在环境变量 GAS_SERVICE_URL 中配置模型服务地址。
    干粉(type=1) / 水煤浆(type=2)。
    """
    if not GAS_SERVICE_URL:
        raise HTTPException(
            status_code=503,
            detail="气化预测服务未配置，请设置环境变量 GAS_SERVICE_URL",
        )

    gas_type = req.gas_type
    if gas_type == 1:
        data = [
            gas_type,
            req.fine_coal_supply,
            req.fine_coal_tm,
            req.steam_supply,
            req.oxygen_input_supply,
            req.oxygen_purity,
            req.oxygen_input_tm,
            req.gas_mpa,
            req.ash_carbon_rate,
            req.loss_hot_factor,
            req.c,
            req.h,
            req.o,
            req.n,
            req.s,
            req.mt,
            req.ash,
            req.calorific,
            0,
            req.steam_tm,
            req.n2_input_supply,
        ]
    else:
        data = [
            gas_type,
            req.coal_slurry_flow,
            req.coal_slurry_tm,
            req.coal_slurry_concentration,
            req.oxygen_input_supply,
            req.oxygen_purity,
            req.oxygen_input_tm,
            req.gas_mpa,
            req.ash_carbon_rate,
            req.loss_hot_factor,
            req.c,
            req.h,
            req.o,
            req.n,
            req.s,
            req.mt,
            req.ash,
            req.calorific,
        ]

    payload = {"type": gas_type, "data": data}

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(GAS_SERVICE_URL, json=payload)
            resp.raise_for_status()
            result = resp.json()
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502, detail=f"气化模型服务请求失败: {exc}"
        ) from exc

    # 解析结果列表
    try:
        r = GasPredictResponse(
            oxygen_coal_rate=str(result[0]),
            loss_hot=str(result[1]),
            gas_tm=str(result[2]),
            dry_gas_output=str(result[3]),
            lime_ash_output=str(result[4]),
            co=str(result[5]),
            h2=str(result[6]),
            co2=str(result[7]),
            ch4=str(result[8]),
            h2s=str(result[9]),
            n2=str(result[10]),
            h2o=str(result[11]),
            oxygen_consume=str(result[12]),
            coal_consume=str(result[13]),
        )
        if gas_type == 1:
            r.steam_consume = str(result[14])
            r.create_gas_rate = str(result[15])
            r.valid_gas_rate = str(result[16])
            r.cold_gas_rate = str(result[17])
            r.carbon_convert_rate = str(result[18])
            r.n_coal_rate = str(result[19])
        else:
            r.create_gas_rate = str(result[15])
            r.valid_gas_rate = str(result[16])
            r.cold_gas_rate = str(result[17])
            r.carbon_convert_rate = str(result[18])
        return r
    except (IndexError, KeyError) as exc:
        raise HTTPException(
            status_code=502, detail=f"解析气化模型结果失败: {exc}"
        ) from exc

