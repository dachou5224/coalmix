"""
兼容入口模块

说明：
- 早期 `main.py` 曾包含完整的 FastAPI 应用与业务逻辑；
- 现在所有实际逻辑已迁移到 `app/*` 结构中：
  - 应用入口:       `app.main:app`
  - 路由与接口:     `app.api`
  - 计算与分析逻辑: `app.core.calculate`, `app.analyse`

本文件仅保留一个薄壳，供：
- 仍使用 `uvicorn main:app` 的启动方式；
- 或 `from main import app` 的导入方式；
重定向到真正的应用实例。

推荐新的启动方式：

    uvicorn app.main:app --reload
"""

from app.main import app
