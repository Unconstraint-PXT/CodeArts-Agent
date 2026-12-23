# CodeArts Agent

本仓库为 CodeArts Agent 项目归档，包含高校 AI 学术事务轻量化助手，以及 CodeArts Agent 的相关配置与示例目录。

## 目录结构

```
.
├── ai-college-academic-assistant/   # 高校 AI 学术事务轻量化助手（主项目）
│   ├── backend/                     # Python 3.10+ / FastAPI 后端
│   ├── frontend/                    # Vue3 + Vite + Element Plus 前端
│   ├── spec.md / design.md / tasks.md
│   └── README.md                    # 详细功能、启动与测试账号说明
├── demo/                            # 示例目录
├── .codeartsdoer/                   # CodeArts Agent 配置（agents / skills / mcp / rule / .codebase）
└── .merkle-snapshot.json            # 项目文件快照清单
```

## 主项目简介

**高校 AI 学术事务轻量化助手**：面向学生端、教师端、管理端的 Web 应用，覆盖证书上传、本地模拟 OCR 识别、综测加分核算、申报审核、AI 预审、自动排名与报表导出等流程。

- 后端：Python 3.10+ / FastAPI；开发模式默认 SQLite + 内存缓存，无需额外部署 OpenGauss / Redis
- 前端：Vue3 + Vite + Element Plus
- AI / OCR：本地模拟实现，不调用外部接口

## 快速开始

```bash
# 后端
cd ai-college-academic-assistant/backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
# API 文档: http://localhost:8000/docs

# 前端（另开终端）
cd ai-college-academic-assistant/frontend
npm install
npm run dev
# 访问: http://localhost:5173
```

完整功能清单、测试账号与环境变量配置见 [ai-college-academic-assistant/README.md](ai-college-academic-assistant/README.md)。
