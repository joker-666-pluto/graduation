# 毕设项目

面向多应用场景的无泄漏联合计算系统，基于 CKKS 同态加密在单机环境下模拟多方隐私保护联合统计与联合建模。前后端分离，分别放在不同子目录中。

## 项目结构

- `frontend/`：基于 Vue 3 + Vite 的前端应用（Vue Router + Pinia + ECharts）
- `backend/`：基于 FastAPI 的后端服务（TenSEAL CKKS 同态加密）

## 前端启动

```bash
cd frontend
npm install
npm run dev
```

前端开发服务器运行在 `http://localhost:5173`，通过 Vite 代理将 `/module1` 和 `/health` 请求转发到后端。

## 后端启动

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

后端 API 运行在 `http://127.0.0.1:8000`。

## 模块 1 功能概览

### 数据集管理

支持三种真实数据集的预览与多参与方切分：

| 数据集 | 来源 | 应用场景 |
|---|---|---|
| `diabetes` | scikit-learn | 多医院联合疾病统计 |
| `breast_cancer` | scikit-learn | 多医院联合疾病统计 |
| `adult_income` | UCI Adult | 多银行联合风险分析 |

切分策略支持 IID（随机均匀分配）和 Non-IID（按标签排序后顺序切割）。

### 安全联合统计

基于 TenSEAL CKKS 同态加密实现，所有任务均同时返回安全计算结果与明文基准对比：

- 联合均值、联合方差、联合频数统计
- 联合皮尔逊相关性分析
- 联合线性回归（支持 Ridge 正则化）
- 联合逻辑回归（二分类，支持 L2 正则化）

### 实验记录

所有实验运行结果持久化到 SQLite，支持历史记录查询与回看。

### 前端页面

| 路径 | 页面 | 功能 |
|---|---|---|
| `/` | 总览页 | 数据集概览、CKKS 加密链路流程图、阶段耗时可视化 |
| `/workspace` | 实验工作台 | 任务配置、参数调整、一键运行实验、结果可视化对比 |
| `/records` | 实验记录 | 历史实验列表、搜索筛选、记录详情回看 |

### 后端 API 路由

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/module1/datasets` | 列出所有可用数据集 |
| GET | `/module1/datasets/{name}` | 获取数据集详情 |
| POST | `/module1/datasets/partition` | 数据集切分预览 |
| POST | `/module1/analysis/stats/mean` | 安全联合均值 |
| POST | `/module1/analysis/stats/variance` | 安全联合方差 |
| POST | `/module1/analysis/stats/frequency` | 安全联合频数统计 |
| POST | `/module1/analysis/correlation/pearson` | 安全皮尔逊相关性 |
| POST | `/module1/analysis/regression/linear` | 安全联合线性回归 |
| POST | `/module1/analysis/regression/logistic` | 安全联合逻辑回归 |
| POST | `/module1/analysis/experiments/run` | 执行实验并保存记录 |
| GET | `/module1/analysis/experiments/records` | 查询实验记录列表 |
| GET | `/module1/analysis/experiments/records/{id}` | 查询单条实验记录 |

### 开发进度文档

- `backend/docs/module1_phase1_progress.md`
