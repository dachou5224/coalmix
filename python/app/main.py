"""
FastAPI 应用入口

说明：
- 本模块是轻量级配煤服务的统一入口；
- 目前只挂载已有的配煤计算路由（`app.api.blend`）；
- 后续会在这里集中挂载 `/api/v1/convert`、`/api/v1/analyse/boxplot`、`/api/v1/gas/predict` 等接口。
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import blend  # 旧版简化配煤接口
from app.api import router as v1_router  # v1 统一接口


app = FastAPI(
    title="配煤计算服务",
    description=(
        "Coal Blend Calculation API\n\n"
        "核心功能（当前已实现）：\n"
        "- 配煤计算 `/api/blend/calculate` — 二元/三元加权混合，返回混合煤质指标\n\n"
        "后续将扩展：\n"
        "- 基准换算 `/api/v1/convert` — ad/ar/d/daf 各基准互转\n"
        "- 箱线图分析 `/api/v1/analyse/boxplot` — 统计分析（Q1/Q3/IQR/异常值）\n"
        "- 气化预测 `/api/v1/gas/predict` — 代理外部气化模型（干粉/水煤浆）\n"
    ),
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 旧版简化接口：保留 /api/blend/calculate（仅二元/三元配煤）
app.include_router(blend.router, prefix="/api")

# v1 接口：/api/v1/blend/calculate, /api/v1/convert, /api/v1/analyse/boxplot, /api/v1/gas/predict
app.include_router(v1_router, prefix="/api/v1")


@app.get("/health", tags=["健康检查"])
async def health() -> dict:
    """健康检查接口"""
    return {"status": "ok", "service": "coalmix-blend-api"}

