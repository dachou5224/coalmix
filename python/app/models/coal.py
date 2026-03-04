"""
煤质与配煤 Pydantic 模型（对应原 Coal.java, BlendCoal.java）
无数据库模式，仅用于请求/响应校验
"""

from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class CoalBase(BaseModel):
    """煤质基础信息"""

    coal_name: str = Field(..., description="煤种名称")
    mad: Optional[Decimal] = Field(None, description="空气干燥基水分")
    ad: Optional[Decimal] = Field(None, description="灰分")
    vdaf: Optional[Decimal] = Field(None, description="挥发分")
    mt: Optional[Decimal] = Field(None, description="全水分")
    qnet_ar: Optional[Decimal] = Field(None, description="收到基低位发热量")


class BlendCoalInput(BaseModel):
    """配煤计算输入"""

    coal1: CoalBase
    coal2: CoalBase
    coal3: Optional[CoalBase] = None
    ratio1: Decimal = Field(..., ge=0, le=1)
    ratio2: Decimal = Field(..., ge=0, le=1)
    ratio3: Optional[Decimal] = Field(None, ge=0, le=1)


class BlendCoalResult(BaseModel):
    """配煤计算结果"""

    ad: Optional[Decimal] = None
    vdaf: Optional[Decimal] = None
    mt: Optional[Decimal] = None
    qnet_ar: Optional[Decimal] = None
