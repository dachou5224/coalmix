# Coalmix 配煤服务

本仓库为配煤计算与灰熔点预测相关代码。

- **主应用**：`python/` — 基于 FastAPI 的配煤 API 与静态前端，部署与开发请进入该目录，详见 [python/README.md](python/README.md)。运行所需文件（含灰熔点模型 pkl）均在此目录下，`git pull` 后即可部署。与 chem_portal 的 Docker 内网直连方式及 VPS 命令见 python/README 中「与 chem_portal 内网直连」小节。
- **参考与历史**：`_archive/` — 含 Java 参考实现（`java_ref`）与灰熔点模型参考（`nice2-py-develop`）。该目录已加入 `.gitignore`，不会随仓库提交或拉取；仅本地保留供参考或补拷模型时使用。
