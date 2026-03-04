"""
配煤计算 API
无数据库模式，计算结果直接返回
"""

from fastapi import APIRouter

from app.core.calculate import calculate_2_blend, calculate_3_blend
from app.models.coal import BlendCoalInput, BlendCoalResult

router = APIRouter(prefix="/blend", tags=["配煤计算"])


@router.post("/calculate", response_model=BlendCoalResult)
async def calculate_blend(blend_input: BlendCoalInput) -> BlendCoalResult:
    """
    配煤计算（二元或三元）
    无数据库，计算结果直接返回
    """
    c1, c2 = blend_input.coal1, blend_input.coal2
    r1, r2 = blend_input.ratio1, blend_input.ratio2

    if blend_input.coal3 and blend_input.ratio3 is not None:
        c3, r3 = blend_input.coal3, blend_input.ratio3
        ad = calculate_3_blend(c1.ad, r1, c2.ad, r2, c3.ad, r3)
        vdaf = calculate_3_blend(c1.vdaf, r1, c2.vdaf, r2, c3.vdaf, r3)
        mt = calculate_3_blend(c1.mt, r1, c2.mt, r2, c3.mt, r3)
        qnet_ar = calculate_3_blend(c1.qnet_ar, r1, c2.qnet_ar, r2, c3.qnet_ar, r3)
    else:
        ad = calculate_2_blend(c1.ad, r1, c2.ad, r2)
        vdaf = calculate_2_blend(c1.vdaf, r1, c2.vdaf, r2)
        mt = calculate_2_blend(c1.mt, r1, c2.mt, r2)
        qnet_ar = calculate_2_blend(c1.qnet_ar, r1, c2.qnet_ar, r2)

    return BlendCoalResult(ad=ad, vdaf=vdaf, mt=mt, qnet_ar=qnet_ar)
