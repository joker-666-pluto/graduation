from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.analysis import router as analysis_router
from app.api.dataset import router as dataset_router
from app.api.federated import router as federated_router


app = FastAPI(
    title="Graduation Project API",
    description="面向多应用场景的无泄漏联合计算毕设后端服务。",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def read_root() -> dict[str, str]:
    return {"message": "Graduation Project API is running."}


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(dataset_router, prefix="/module1", tags=["模块1-数据集"])
app.include_router(analysis_router, prefix="/module1", tags=["模块1-安全分析"])
app.include_router(federated_router, prefix="/module2", tags=["模块2-联邦学习"])
