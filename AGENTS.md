# AGENTS.md

这是一个毕设系统的项目工作区，前端和后端分别独立维护在不同目录下。

## 项目结构

- `frontend/`：基于 Vue 3 和 Vite 的前端应用（Vue Router 4 + Pinia 3 + ECharts 6 + Lucide Icons）
- `backend/`：使用 `uv` 管理环境与依赖的 FastAPI 后端应用（TenSEAL CKKS 同态加密）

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
- 路由：`frontend/src/router/index.js`（Vue Router 4，History 模式，3 条路由懒加载）
- 状态管理：`frontend/src/stores/analysis.js`（Pinia 3，Composition API 风格）
- 常量定义：`frontend/src/constants/analysis.js`
- 工具函数：`frontend/src/lib/formatters.js`
- 页面组件：`frontend/src/pages/`（OverviewPage、WorkspacePage、RecordsPage）
- 通用组件：`frontend/src/components/`（13 个可复用组件）
- 图表：ECharts 6（按需引入 Bar / Line / Pie + Grid / Tooltip / Legend）
- 图标：Lucide Icons（Vue 版）
- 主题：CSS 变量实现亮/暗双主题，通过 `data-theme` 属性切换
- HTTP 请求：原生 `fetch`，统一封装在 Store 的 `apiRequest` 方法中
- 开发代理：`vite.config.js` 将 `/module1` 和 `/health` 代理到 `http://127.0.0.1:8000`
- 本地开发：

```bash
cd frontend
npm install
npm run dev
```

## 后端说明

- 环境与依赖管理工具：`uv`
- Python 版本：>=3.13, <3.14
- 应用入口：`backend/app/main.py`
- 路由层：`backend/app/api/`（dataset.py、analysis.py）
- 数据模型：`backend/app/schemas/`（dataset.py、analysis.py）
- 服务层：`backend/app/services/`（dataset_service、he_service、stats_service、correlation_service、regression_service、experiment_service）
- 数据存储：`backend/data/`（数据集缓存、SQLite 实验数据库）
- 测试：`backend/tests/`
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

- 当后端新增模块时，在 `backend/app/api/` 和 `backend/app/services/` 下添加对应模块，并在 `main.py` 中注册路由。
- 当前 API 调用集中在 Pinia Store 的 `apiRequest` 方法中；如果接口规模继续增长，可考虑抽离为独立的 API 层（如 `frontend/src/api/`）。
- 前端组件数量增加后，可将通用组件按功能分组（如表单类、图表类、布局类）。
