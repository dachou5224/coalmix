# 配煤计算服务 Coalmix API

基于 **FastAPI** 的轻量级配煤核心计算服务，从 Java Spring Boot 项目 `nice2` 迁移而来，适合作为个人网站的煤质工具模块使用。

- 无数据库（所有数据通过 API 传入/传出）
- 无认证/权限（可由 Nginx 或上层应用自行控制）
- 核心能力：配煤计算、基准换算、箱线图分析，可选气化预测代理

---

## 功能概览

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/v1/blend/calculate` | POST | 2~5 种煤加权配煤计算 |
| `/api/v1/ashFusion/predict` | POST | 灰熔点温度预测（内嵌新版模型，可选远程 `ASH_FUSION_URL`） |
| `/api/v1/convert` | POST | 煤质基准换算（ad/ar/d/daf） |
| `/api/v1/analyse/boxplot` | POST | 箱线图统计分析 |
| `/api/v1/gas/predict` | POST | 气化性能预测（代理外部模型，需配置 `GAS_SERVICE_URL`） |
| `/api/blend/calculate` | POST | 旧版简化配煤接口（二元/三元，使用简化模型） |
| `/health` | GET | 服务健康检查 |

---

## 快速启动

### 方式一：本地虚拟环境（推荐）

```bash
cd coalmix/python

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

启动后访问：

- 文档：`http://localhost:8000/docs`
- ReDoc：`http://localhost:8000/redoc`
- 健康检查：`http://localhost:8000/health`

> 说明：仍可以使用 `uvicorn main:app`，但 `main.py` 只是一个薄壳，内部转发到 `app.main:app`。

### 方式二：Docker / Docker Compose

> 当前 Docker 构建依赖拉取基础镜像 `python:3.9-slim`，需要能够访问 Docker Hub。如网络受限，可优先使用方式一。

在 `coalmix/python` 目录下：

```bash
docker compose up -d
```

默认会构建并启动 `coal-blend-api` 容器，端口映射 `8000:8000`。

**与 chem_portal 内网直连（VPS）**：本仓库 `docker-compose.yml` 已加入外部网络 `chem_shared`，与 chem_portal 共用该网络后，门户可通过 `http://coal-blend-api:8000/api/v1` 直连本服务。VPS 端操作顺序：

```bash
# 1. 创建共享网络（仅首次执行一次）
docker network create chem_shared

# 2. 先启动本仓库（coalmix 后端）
cd /path/to/coalmix/python
docker compose build
docker compose up -d

# 3. 再启动 chem_portal
cd /path/to/chem_portal
docker compose build
docker compose up -d
```

环境变量：

- `GAS_SERVICE_URL`：可选，配置外部气化预测模型服务地址（不配置时 `/api/v1/gas/predict` 会返回 503）。
- **灰熔点（内嵌模型，方案 2）**：不再依赖 Flask；默认使用进程内内嵌新版模型。
  - `ASH_FUSION_MODE`：可选，`local` 使用内嵌模型，`remote` 使用远程服务；**未配置 `ASH_FUSION_URL` 时自动视为本地模式**。
  - `ASH_FUSION_URL`：可选，配置远程灰熔点服务地址；配置后且未显式设 `ASH_FUSION_MODE=local` 时走远程。
  - `ASH_FUSION_MODEL`：可选，模型名称（如 `SVR`、`KNNR`、`XGBR`、`RFR`），默认 `SVR`。
  - 模型文件位置：`app/core/ash_fusion/runtime_model/`，对应 `{模型}_{FT|DT|ST|HT}.pkl` 已纳入本仓库，`git pull` 后即可使用；若缺失可从本仓库 `_archive/nice2-py-develop/service/runtime_model/` 拷贝补全。

---

## 部署到个人网站

### 1. 仅后端 API（已有）

假设你的 API 运行在本机 `127.0.0.1:8000`，可以在 Nginx 中增加一段反向代理，把服务挂载到 `/coal-api/`：

```nginx
location /coal-api/ {
    proxy_pass http://127.0.0.1:8000/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

这样前端或其他服务就可以通过 `https://your-site.com/coal-api/api/v1/...` 调用接口。

### 2. 前端 + 后端一体化部署（新增）

当前仓库下新增了一个纯静态前端界面：

```text
coalmix/python/frontend/
├── index.html
└── assets/
    ├── styles.css
    └── app.js
```

- `index.html`：单页应用入口，主要功能为**配煤计算**（含煤种基准换算、混煤结果展示与混煤灰熔点预测）。
- `app.js`：使用 `fetch` 调用后端 `/api/v1/...` 接口，默认 `API_BASE = "/api/v1"`。箱线图等接口仍可由后端提供，前端未单独入口。

推荐做法是：

1. **后端 FastAPI**：保持运行在 `127.0.0.1:8000`；
2. **前端静态文件**：拷贝 `frontend/` 目录内容到 VPS 某个目录（例如 `/var/www/coal-frontend/`）；
3. **Nginx 配置**：同时挂载前端页面和后端 API，例如：

```nginx
# 前端页面，挂在 /coal/ 路径下
location /coal/ {
    alias /var/www/coal-frontend/;
    index index.html;
    try_files $uri $uri/ /coal/index.html;
}

# 后端 API，挂在 /coal-api/ 路径下
location /coal-api/ {
    proxy_pass http://127.0.0.1:8000/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

前端中，`app.js` 会从 `window.COALMIX_API_BASE` 读取 API 根地址，若未设置则默认为 `"/api/v1"`。  
在挂了 `/coal-api/` 前缀的场景下，可以在 `index.html` 中增加一段脚本覆盖配置：

```html
<script>
  window.COALMIX_API_BASE = "/coal-api/api/v1";
</script>
<script src="assets/app.js"></script>
```

这样访问 `https://your-site.com/coal/` 即可打开前端页面，前端会通过 `https://your-site.com/coal-api/api/v1/...` 调用后端接口。

---

## 接口示例

### 1. 配煤计算 `/api/v1/blend/calculate`

```bash
curl -X POST http://localhost:8000/api/v1/blend/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "blend_name": "A+B混煤",
    "items": [
      {"coal": {"coal_name": "神华煤", "mad": 8.5, "ad": 10.2, "vdaf": 35.6,
                "qnet_ad": 24.5, "c_ad": 65.3, "h_ad": 4.2, "s_d": 0.45}, "ratio": 60},
      {"coal": {"coal_name": "大同煤", "mad": 6.0, "ad": 15.0, "vdaf": 30.0,
                "qnet_ad": 22.0, "c_ad": 60.0, "h_ad": 3.8, "s_d": 0.80}, "ratio": 40}
    ]
  }'
```

返回示例（截断）：

```json
{
  "blend_name": "A+B混煤",
  "ratios": [60.0, 40.0],
  "coal_names": ["神华煤", "大同煤"],
  "result": {
    "coal_name": "神华煤",
    "mad": 7.5,
    "ad": 12.12,
    "vdaf": 33.36,
    "qnet_ad": 23.5,
    "c_ad": 63.18,
    "h_ad": 4.04,
    "s_d": 0.59,
    "...": "..."
  }
}
```

### 2. 基准换算 `/api/v1/convert`

```bash
curl -X POST http://localhost:8000/api/v1/convert \
  -H "Content-Type: application/json" \
  -d '{
    "value": 35.6,
    "from_basis": "daf",
    "to_basis": "ad",
    "mad": 8.5,
    "ash_ad": 10.2
  }'
```

返回：

```json
{
  "original_value": 35.6,
  "from_basis": "daf",
  "to_basis": "ad",
  "converted_value": 28.94
}
```

### 3. 箱线图分析 `/api/v1/analyse/boxplot`

```bash
curl -X POST http://localhost:8000/api/v1/analyse/boxplot \
  -H "Content-Type: application/json" \
  -d '{
    "field_name": "热值",
    "data": [22.1, 23.5, 24.0, 24.5, 25.0, 25.2, 40.0]
  }'
```

返回示例：

```json
{
  "field_name": "热值",
  "q1": 23.62,
  "q3": 24.88,
  "iqr": 1.25,
  "upper_fence": 26.75,
  "lower_fence": 21.75,
  "median": 24.25,
  "mean": 26.52,
  "outliers": [40.0]
}
```

### 4. 气化预测 `/api/v1/gas/predict`（可选）

> 前提：配置了 `GAS_SERVICE_URL`，指向已部署的气化模型服务（接口协议需与 Java 版本一致）。

请求体示例略，可参考 `app.models.GasPredictRequest` 的字段定义。

### 5. 灰熔点温度预测 `/api/v1/ashFusion/predict`

> **默认使用内嵌模型**（无需配置 `ASH_FUSION_URL`）。可选配置 `ASH_FUSION_URL` 与 `ASH_FUSION_MODE=remote` 走远程服务。

```bash
curl -X POST http://localhost:8000/api/v1/ashFusion/predict \
  -H "Content-Type: application/json" \
  -d '{
    "coal": {
      "coal_name": "示例煤",
      "sio2": 48.98,
      "al2o3": 18.14,
      "fe2o3": 10.02,
      "cao": 12.38,
      "mgo": 1.36,
      "so3": 4.76,
      "tio2": 0.79,
      "k2o": 1.53,
      "na2o": 1.06,
      "p2o5": 0.67
    }
  }'
```

响应示例（具体数值取决于模型）：

```json
{
  "coal": {
    "coal_name": "示例煤",
    "sio2": 48.98,
    "al2o3": 18.14,
    "fe2o3": 10.02,
    "cao": 12.38,
    "mgo": 1.36,
    "so3": 4.76,
    "tio2": 0.79,
    "k2o": 1.53,
    "na2o": 1.06,
    "p2o5": 0.67,
    "ft": 1300.5,
    "dt": 1180.2,
    "st": 1235.8,
    "ht": 1278.4
  },
  "ft": 1300.5,
  "dt": 1180.2,
  "st": 1235.8,
  "ht": 1278.4,
  "model": ""
}

---

## 项目结构（当前）

```text
coalmix/python/
├── app/
│   ├── main.py              # FastAPI 应用入口（挂载 /api 和 /api/v1）
│   ├── __init__.py
│   ├── core/
│   │   ├── calculate.py     # 配煤计算与基准换算（移植自 CalculateUtils.java）
│   │   ├── ash_fusion_client.py   # 灰熔点预测客户端（本地/远程分支）
│   │   ├── ash_fusion_internal.py  # 灰熔点内嵌预测入口
│   │   └── ash_fusion/       # 内嵌模型逻辑与运行时
│   │       ├── delivery_service.py
│   │       ├── runtime_model/      # *.pkl 已纳入仓库，pull 即用
│   │       └── stub/               # pkl 反序列化占位模块
│   ├── analyse.py           # 箱线图统计分析（移植自 AnalyseUtil.java）
│   ├── api/
│   │   ├── blend.py         # 旧版简化配煤接口 (/api/blend/...)
│   │   └── __init__.py      # v1 接口路由 (/api/v1/...)
│   └── models/
│       ├── coal.py          # 简化模型 (CoalBase / BlendCoalInput / BlendCoalResult)
│       └── __init__.py      # 统一模型 (CoalQuality / BlendRequest / Convert / BoxPlot / GasPredict)
├── frontend/
│   ├── index.html           # 配煤计算单页（含基准换算、混煤灰熔点）
│   └── assets/
│       ├── app.js
│       └── styles.css
├── tests/
│   └── test_core.py         # 核心单元测试
├── test_ash_fusion.py       # 灰熔点接口/内嵌模型自测
├── main.py                  # 薄壳入口，转发到 app.main:app
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 测试说明

### 核心计算与分析测试

在 `coalmix/python` 目录下：

```bash
source .venv/bin/activate
python tests/test_core.py
```

或安装 pytest 后：

```bash
pip install pytest
pytest tests/test_core.py
```

### API 层自测建议

使用浏览器打开 `http://localhost:8000/docs`，依次测试：

- `GET /health`
- `POST /api/v1/blend/calculate`（可带 `enable_ash_fusion: true` 验证混煤灰熔点）
- `POST /api/v1/convert`
- `POST /api/v1/ashFusion/predict`
- `POST /api/v1/analyse/boxplot`

确认响应与上面示例一致即可。

---

## 已简化/忽略的模块

| 原 Java 模块 | 处理方式 | 原因 |
|-------------|---------|------|
| 认证 / 权限       | 忽略   | 个人网站可用 Nginx BasicAuth 或上层应用控制 |
| MyBatis Plus / 数据库 | 忽略   | 当前为纯计算服务，如有需要可后续接入数据库 |
| Excel 导入导出      | 忽略   | 可后续用 openpyxl/pandas 扩展 |
| Swagger 注解       | FastAPI 自动生成文档 | 无需额外配置 |
| 线程池 / 异步机制    | 使用 Uvicorn/FastAPI 原生异步 | 简化实现 |

---

## 同步 Git / 部署前检查

- **运行所需均在 `python/` 下**：无需从 `_archive` 拷贝；灰熔点模型 pkl 位于 `app/core/ash_fusion/runtime_model/` 且已纳入仓库（`.gitignore` 已白名单该目录 pkl）。
- **提交前建议**：确认未提交 `.venv/`、`__pycache__/`、`.env`；若使用根目录 `_archive/`，已忽略不会提交。
- **VPS 拉取后**：进入 `python/`，安装依赖 `pip install -r requirements.txt`，启动 `uvicorn app.main:app --host 0.0.0.0 --port 8000` 即可；灰熔点内嵌模型无需额外配置。

