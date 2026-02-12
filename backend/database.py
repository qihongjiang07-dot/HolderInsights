"""
数据库连接配置
"""
from sqlmodel import create_engine, Session, SQLModel
from typing import Generator
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 获取数据库连接URL
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

# 创建数据库引擎
# pool_pre_ping=True: 每次从连接池取连接前先ping一下,确保连接有效
# echo=True: 开发环境下打印SQL语句(生产环境可关闭)
engine = create_engine(
    DATABASE_URL,
    echo=os.getenv("DEBUG", "False").lower() == "true",
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)


def create_db_and_tables():
    """
    创建数据库表(仅在首次运行时调用)
    """
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """
    获取数据库会话(依赖注入)

    使用示例:
    @app.get("/")
    def read_root(session: Session = Depends(get_session)):
        ...
    """
    with Session(engine) as session:
        yield session


# 同步会话上下文管理器
def get_db_session():
    """
    获取数据库会话(上下文管理器)

    使用示例:
    with get_db_session() as session:
        result = session.exec(select(Stock))
    """
    return Session(engine)
