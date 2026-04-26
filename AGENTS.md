# AGENTS.md

这是一个毕设系统的项目工作区，前端和后端分别独立维护在不同目录下。

## 项目结构

- `frontend/`：基于 Vue 3 和 Vite 的前端应用
- `backend/`：使用 `uv` 管理环境与依赖的 FastAPI 后端应用

## 协作约定

- 前端和后端的改动应尽量限制在各自目录内，除非接口契约或共享配置发生变化。
- 优先采用小步迭代的方式修改代码，避免一次性大范围重写脚手架。
- 保持当前技术栈不变：前端使用 Vue 3，后端使用 FastAPI。
- 如果接口契约发生变更，应尽量在同一次任务中同步更新后端接口和前端调用方。
- 从现在开始，项目中的所有文档均使用中文撰写，包括但不限于 `README.md`、`AGENTS.md`、开发说明、部署说明、接口文档和注释性文档。

## 前端说明

- 包管理器：`npm`
- 入口文件：`frontend/src/main.js`
- 根组件：`frontend/src/App.vue`
- 本地开发：

```bash
cd frontend
npm install
npm run dev
```

## 后端说明

- 环境与依赖管理工具：`uv`
- 应用入口：`backend/app/main.py`
- 安装依赖：

```bash
cd backend
uv sync
```

- 本地启动 API：

```bash
cd backend
uv run uvicorn app.main:app --reload
```

## 开发规范

- 新增或调整 Python 依赖时，更新 `backend/pyproject.toml`，并同步刷新 `backend/uv.lock`。
- 新增或调整前端依赖时，更新 `frontend/package.json`。
- 保持 `README.md` 中的命令说明与仓库实际可执行方式一致。
- 不要提交 `__pycache__/`、`node_modules/` 等生成缓存目录。

## 建议优先扩展方向

- 当前端页面逐渐增多后，可以在 `frontend/` 中引入 Vue Router 和 Pinia。
- 当后端接口数量增加后，可以将 `backend/app/` 下的路由拆分为独立模块。
- 在前后端真实联调前，建议先补一个统一的 API 配置层。
