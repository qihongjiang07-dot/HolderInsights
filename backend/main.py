"""
HolderInsights - FastAPI 主入口
股东持股追踪与投资机会发现平台
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 导入路由
from api import stock_view, holder_view, search

# 导入数据库
from database import create_db_and_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    """
    # 启动时执行
    print("🚀 HolderInsights API 启动中...")
    # create_db_and_tables()  # 首次运行时取消注释

    # 启动定时任务调度器
    try:
        from scheduler.jobs import start_scheduler
        start_scheduler()
        print("✅ 定时任务调度器已启动")
    except Exception as e:
        print(f"⚠️ 定时任务调度器启动失败: {e}")

    yield

    # 关闭时执行
    print("👋 HolderInsights API 关闭中...")

    # 停止定时任务调度器
    try:
        from scheduler.jobs import stop_scheduler
        stop_scheduler()
        print("✅ 定时任务调度器已停止")
    except Exception as e:
        print(f"⚠️ 定时任务调度器停止失败: {e}")


# 创建 FastAPI 应用
app = FastAPI(
    title="HolderInsights API",
    description="股东持股追踪与投资机会发现平台",
    version="1.0.0",
    lifespan=lifespan
)

# 配置 CORS (允许前端跨域请求)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5174",  # 前端开发服务器
        "https://ivan.spailab.com",  # 生产环境
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===== 基础路由 =====

@app.get("/")
async def root():
    """
    根路径 - API 信息
    """
    return {
        "app": "HolderInsights API",
        "version": "1.0.0",
        "description": "股东持股追踪与投资机会发现平台",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """
    健康检查
    """
    return {
        "status": "healthy",
        "service": "HolderInsights API"
    }


@app.get("/scheduler/status")
async def scheduler_status():
    """
    查看定时任务调度器状态
    """
    try:
        from scheduler.jobs import get_scheduler_status
        return get_scheduler_status()
    except Exception as e:
        return {
            "error": str(e)
        }


# ===== 包含子路由 =====
app.include_router(stock_view.router, prefix="/api/stock", tags=["个股视图"])
app.include_router(holder_view.router, prefix="/api/holder", tags=["股东视图"])
app.include_router(search.router, prefix="/api/search", tags=["搜索"])


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOLDER_API_HOST", "0.0.0.0")
    port = int(os.getenv("HOLDER_API_PORT", "3704"))

    print(f"🔥 启动服务: http://{host}:{port}")

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,  # 开发环境启用热重载
        log_level="info"
    )
