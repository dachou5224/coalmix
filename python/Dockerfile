# 基于 python:3.9-slim 的轻量级部署
FROM python:3.9-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 暴露端口
EXPOSE 8000

# 启动命令
# 推荐使用 app.main:app 作为统一入口
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
