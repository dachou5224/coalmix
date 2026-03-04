"""
Pydantic 数据模型汇总

说明：
- 这里既保留了早期的简化模型（`CoalBase` 等），也引入了完整的
  `CoalQuality` / `BlendRequest` / `ConvertRequest` / `BoxPlotRequest` /
  `GasPredictRequest` 等模型，方便后续在路由层统一引用。
"""

from typing import Optional

from pydantic import BaseModel, Field

from app.models.coal import CoalBase, BlendCoalInput, BlendCoalResult


# ──────────────────────────────────────────
# 煤质基础数据（完整版本）
# ──────────────────────────────────────────


class CoalQuality(BaseModel):
    """煤质数据（常用分析指标，压缩自 Java Coal/BlendCoal 等实体）"""

    coal_name: Optional[str] = Field(None, description="煤种名称")

    # 工业分析
    mad: Optional[float] = Field(None, description="水分 M-ad (%)")
    ad: Optional[float] = Field(None, description="灰分 A-d (%)")
    vdaf: Optional[float] = Field(None, description="挥发分 V-daf (%)")
    fcad: Optional[float] = Field(None, description="固定碳 FC-ad (%)")
    mt: Optional[float] = Field(None, description="全水分 Mt (%)")

    # 发热量
    qgr_ad: Optional[float] = Field(None, description="高位发热量 ad (MJ/kg)")
    qnet_ad: Optional[float] = Field(None, description="低位发热量 ad (MJ/kg)")
    qgr_ad_kcal: Optional[float] = Field(None, description="高位发热量 ad (kcal/kg)")
    qnet_ad_kcal: Optional[float] = Field(None, description="低位发热量 ad (kcal/kg)")

    # 元素分析
    c_ad: Optional[float] = Field(None, description="碳 C-ad (%)")
    h_ad: Optional[float] = Field(None, description="氢 H-ad (%)")
    o_ad: Optional[float] = Field(None, description="氧 O-ad (%)")
    n_ad: Optional[float] = Field(None, description="氮 N-ad (%)")
    s_d: Optional[float] = Field(None, description="硫 S-d (%)")

    # 有害元素
    p_ad: Optional[float] = Field(None, description="磷 P-ad (%)")
    f_ad: Optional[float] = Field(None, description="氟 F-ad (μg/g)")
    cl_ad: Optional[float] = Field(None, description="氯 Cl-ad (%)")
    hg_ad: Optional[float] = Field(None, description="汞 Hg-ad (μg/g)")
    as_ad: Optional[float] = Field(None, description="砷 As-ad (μg/g)")

    # 灰成分
    fe2o3: Optional[float] = Field(None, description="Fe2O3 (%)")
    sio2: Optional[float] = Field(None, description="SiO2 (%)")
    al2o3: Optional[float] = Field(None, description="Al2O3 (%)")
    cao: Optional[float] = Field(None, description="CaO (%)")
    na2o: Optional[float] = Field(None, description="Na2O (%)")
    k2o: Optional[float] = Field(None, description="K2O (%)")
    mgo: Optional[float] = Field(None, description="MgO (%)")
    so3: Optional[float] = Field(None, description="SO3 (%)")
    tio2: Optional[float] = Field(None, description="TiO2 (%)")
    p2o5: Optional[float] = Field(None, description="P2O5 (%)")
    mno: Optional[float] = Field(None, description="MnO (%)")

    # 灰熔点
    dt: Optional[float] = Field(None, description="变形温度 DT (℃)")
    st: Optional[float] = Field(None, description="软化温度 ST (℃)")
    ht: Optional[float] = Field(None, description="半球温度 HT (℃)")
    ft: Optional[float] = Field(None, description="流动温度 FT (℃)")

    # 黏温
    t2: Optional[float] = Field(None, description="T2.5 (℃)")
    t25: Optional[float] = Field(None, description="T25 (℃)")
    slag_type: Optional[str] = Field(None, description="渣型")

    # 其他
    hgi_rate: Optional[float] = Field(None, description="哈氏可磨指数 (%)")

    class Config:
        json_schema_extra = {
            "example": {
                "coal_name": "神华煤",
                "mad": 8.5,
                "ad": 10.2,
                "vdaf": 35.6,
                "fcad": 52.1,
                "mt": 11.0,
                "qnet_ad": 24.5,
                "c_ad": 65.3,
                "h_ad": 4.2,
                "s_d": 0.45,
            }
        }


# ──────────────────────────────────────────
# 配煤请求/响应
# ──────────────────────────────────────────


class BlendItem(BaseModel):
    coal: CoalQuality
    ratio: float = Field(..., gt=0, le=100, description="配比 (%)，系统自动归一化")


class BlendRequest(BaseModel):
    blend_name: Optional[str] = Field(None, description="混合煤名称")
    items: list[BlendItem] = Field(
        ..., min_length=2, max_length=5, description="2~5种煤及配比"
    )
    enable_ash_fusion: bool = Field(
        False,
        description="是否对混合煤进行灰熔点预测（需配置 ASH_FUSION_URL）",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "blend_name": "A+B混煤",
                "items": [
                    {
                        "coal": {
                            "coal_name": "神华煤",
                            "mad": 8.5,
                            "ad": 10.2,
                            "vdaf": 35.6,
                            "qnet_ad": 24.5,
                            "c_ad": 65.3,
                            "h_ad": 4.2,
                            "s_d": 0.45,
                        },
                        "ratio": 60,
                    },
                    {
                        "coal": {
                            "coal_name": "大同煤",
                            "mad": 6.0,
                            "ad": 15.0,
                            "vdaf": 30.0,
                            "qnet_ad": 22.0,
                            "c_ad": 60.0,
                            "h_ad": 3.8,
                            "s_d": 0.8,
                        },
                        "ratio": 40,
                    },
                ],
            }
        }


class BlendResponse(BaseModel):
    blend_name: Optional[str]
    ratios: list[float]
    coal_names: list[str]
    result: CoalQuality


# ──────────────────────────────────────────
# 单位换算
# ──────────────────────────────────────────


class ConvertRequest(BaseModel):
    value: float = Field(..., description="待换算的值")
    from_basis: str = Field(..., description="原基准: ad / daf / d")
    to_basis: str = Field(..., description="目标基准: ar / daf / d / ad")
    mad: Optional[float] = Field(None, description="空干基水分 Mad (%)")
    mt: Optional[float] = Field(None, description="全水分 Mt (%) — 换算到 ar 时必填")
    ash_ad: Optional[float] = Field(
        None, description="灰分 Ad (%) — 换算到/从 daf 时必填"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "value": 35.6,
                "from_basis": "daf",
                "to_basis": "ad",
                "mad": 8.5,
                "ash_ad": 10.2,
            }
        }


class ConvertResponse(BaseModel):
    original_value: float
    from_basis: str
    to_basis: str
    converted_value: Optional[float]


# ──────────────────────────────────────────
# 箱线图分析
# ──────────────────────────────────────────


class BoxPlotRequest(BaseModel):
    field_name: Optional[str] = Field(None, description="指标名称（用于响应标注）")
    data: list[float] = Field(..., min_length=4, description="数据列表，至少4个点")


class BoxPlotResponse(BaseModel):
    field_name: Optional[str]
    q1: Optional[float]
    q3: Optional[float]
    iqr: Optional[float]
    upper_fence: Optional[float]
    lower_fence: Optional[float]
    median: Optional[float]
    mean: Optional[float]
    outliers: list[float]


# ──────────────────────────────────────────
# 气化预测
# ──────────────────────────────────────────


class GasPredictRequest(BaseModel):
    gas_type: int = Field(..., description="气化类型: 1=干粉, 2=水煤浆")

    # 干粉专用
    fine_coal_supply: Optional[float] = Field(
        None, description="入炉粉煤量 (kg/h)"
    )
    fine_coal_tm: Optional[float] = Field(None, description="粉煤温度 (K)")
    steam_supply: Optional[float] = Field(None, description="入炉蒸汽量 (kg/h)")
    steam_tm: Optional[float] = Field(None, description="蒸汽温度 (K)")
    n2_input_supply: Optional[float] = Field(None, description="入炉氮气量 (kg/h)")

    # 水煤浆专用
    coal_slurry_flow: Optional[float] = Field(
        None, description="入炉水煤浆流量 (kg/h)"
    )
    coal_slurry_tm: Optional[float] = Field(None, description="水煤浆温度 (K)")
    coal_slurry_concentration: Optional[float] = Field(
        None, description="煤浆浓度 (%)"
    )

    # 公共参数
    oxygen_input_supply: float = Field(..., description="入炉氧气量 (m3/h)")
    oxygen_purity: float = Field(..., description="氧气纯度 (%)")
    oxygen_input_tm: float = Field(..., description="入炉氧气温度 (K)")
    gas_mpa: float = Field(..., description="气化压力 (MPa)")
    ash_carbon_rate: float = Field(..., description="灰渣中残碳含量 (%)")
    loss_hot_factor: float = Field(..., description="气化炉热损失系数 (%)")

    # 煤质
    c: float = Field(..., description="碳 C (%)")
    h: float = Field(..., description="氢 H (%)")
    o: float = Field(..., description="氧 O (%)")
    n: float = Field(..., description="氮 N (%)")
    s: float = Field(..., description="硫 S (%)")
    mt: float = Field(..., description="全水分 Mt (%)")
    ash: float = Field(..., description="灰分 (%)")
    calorific: float = Field(..., description="煤热值 (kJ/kg)")


class GasPredictResponse(BaseModel):
    oxygen_coal_rate: Optional[str] = Field(None, description="氧煤比 (kg/kg)")
    loss_hot: Optional[str] = Field(None, description="气化炉热损失 (kJ/h)")
    gas_tm: Optional[str] = Field(None, description="气化温度 (℃)")
    dry_gas_output: Optional[str] = Field(None, description="干煤气产量 (m3/h)")
    lime_ash_output: Optional[str] = Field(None, description="灰渣量 (kg/h)")
    co: Optional[str]
    h2: Optional[str]
    co2: Optional[str]
    ch4: Optional[str]
    h2s: Optional[str]
    n2: Optional[str]
    h2o: Optional[str]
    oxygen_consume: Optional[str] = Field(None, description="氧耗 (m3/1000m3)")
    coal_consume: Optional[str] = Field(None, description="煤耗 (kg/1000m3)")
    create_gas_rate: Optional[str] = Field(None, description="产气率 (m3/kg)")
    valid_gas_rate: Optional[str] = Field(None, description="有效气产率 (m3/kg)")
    cold_gas_rate: Optional[str] = Field(None, description="冷煤气效率 (%)")
    carbon_convert_rate: Optional[str] = Field(None, description="碳转化率 (%)")
    steam_consume: Optional[str] = Field(None, description="蒸汽耗 (kg/1000m3)，仅干粉")
    n_coal_rate: Optional[str] = Field(None, description="氮煤比，仅干粉")
    error: Optional[str] = None


# ──────────────────────────────────────────
# 灰熔点预测
# ──────────────────────────────────────────


class AshFusionPredictRequest(BaseModel):
    coal: CoalQuality = Field(
        ..., description="待预测的煤质数据（需包含灰化学组成等指标）"
    )
    model: Optional[str] = Field(
        None,
        description="灰熔点模型名称，可选，对应 Java AshFusionEnum",
    )


class AshFusionPredictResponse(BaseModel):
    coal: CoalQuality = Field(
        ..., description="包含预测灰熔点结果的煤质数据"
    )
    ft: Optional[float] = Field(None, description="流动温度 FT (℃)")
    dt: Optional[float] = Field(None, description="变形温度 DT (℃)")
    st: Optional[float] = Field(None, description="软化温度 ST (℃)")
    ht: Optional[float] = Field(None, description="半球温度 HT (℃)")
    model: Optional[str] = Field(
        None, description="实际使用的灰熔点模型名称"
    )


__all__ = [
    # 早期简化模型
    "CoalBase",
    "BlendCoalInput",
    "BlendCoalResult",
    # 统一模型
    "CoalQuality",
    "BlendItem",
    "BlendRequest",
    "BlendResponse",
    "ConvertRequest",
    "ConvertResponse",
    "BoxPlotRequest",
    "BoxPlotResponse",
    "GasPredictRequest",
    "GasPredictResponse",
    "AshFusionPredictRequest",
    "AshFusionPredictResponse",
]

