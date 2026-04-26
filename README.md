# 毕设项目

这个仓库是毕设系统的项目目录，前后端分离，分别放在不同子目录中。

## 项目结构

- `frontend`：基于 Vue 3 + Vite 的前端项目
- `backend`：基于 FastAPI 的后端项目

## 前端启动

```bash
cd frontend
npm install
npm run dev
```

## 后端启动

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

## 模块 1 当前进度

后端已完成模块 1 第一阶段原型，支持：

- 真实数据集预览与多参与方切分
- 基于 TenSEAL CKKS 的联合均值、方差、频数统计
- 基于 TenSEAL CKKS 的联合皮尔逊相关性分析

当前接入的数据集包括：

- `diabetes`
- `breast_cancer`
- `adult_income`

开发进度文档见：

- `backend/docs/module1_phase1_progress.md`
