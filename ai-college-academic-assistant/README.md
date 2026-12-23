# 高校AI学术事务轻量化助手

## 项目概述

Web网页应用，分为学生端+教师端双角色，支持证书上传、本地模拟OCR识别、综测加分核算、申报审核、AI预审、排名报表等全流程。

## 技术栈

- **后端**: Python 3.10+ / FastAPI
- **前端**: Vue3 + Vite + Element Plus
- **数据库**: OpenGauss (TDE透明加密) / 开发模式降级为 SQLite
- **缓存**: Redis / 降级为内存缓存
- **AI**: 本地模拟，不调用外部接口

## 目录结构

```
ai-college-academic-assistant/
├── backend/              # 后端 FastAPI
│   ├── app/
│   │   ├── api/v1/       # API路由层
│   │   ├── services/     # 服务层（业务逻辑）
│   │   ├── repositories/ # 数据访问层
│   │   ├── models/       # 数据模型层 (SQLAlchemy)
│   │   ├── schemas/      # Pydantic模型
│   │   ├── common/       # 公共模块
│   │   ├── main.py       # 应用入口
│   │   └── seed.py       # 种子数据
│   └── requirements.txt
├── frontend/             # 前端 Vue3
│   ├── src/
│   │   ├── views/        # 页面视图
│   │   ├── api/          # HTTP客户端
│   │   ├── stores/       # Pinia状态管理
│   │   └── router/       # 路由
│   └── package.json
├── spec.md               # 需求规格说明书
├── design.md             # 技术设计文档
└── tasks.md              # 编码任务清单
```

## 快速启动

### 后端

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

访问 API 文档: http://localhost:8000/docs

### 前端

```bash
cd frontend
npm install
npm run dev
```

访问应用: http://localhost:5173

## 测试账号

| 角色 | 账号 | 密码 |
|------|------|------|
| 学生 | 2026001 | 123456 |
| 学生 | 2026002 | 123456 |
| 教师 | T001 | 123456 |
| 教师 | T002 | 123456 |
| 管理员 | admin | admin123 |

## 功能清单

### 学生端
- 证书图片/PDF上传（本地模拟OCR识别）
- 匹配综测加分细则自动核算加分
- 自动生成申报表
- 线上提交材料，查看审核结果

### 教师端
- AI预审（本地模拟智能校验）
- 自动识别重复证书、不合规材料
- 一键计算班级综测总分、自动排名
- 导出Excel报表
- 在线审核，填写驳回意见

### 管理端
- 加分规则配置管理

## 环境配置

后端支持通过环境变量或 `.env` 文件配置，详见 `app/common/config.py`。

开发模式默认使用 SQLite + 内存缓存，无需安装 OpenGauss 和 Redis 即可运行。