# HolderInsights Backend

股东持股追踪与投资机会发现平台 - 后端 API

## 技术栈

- **Web 框架**: FastAPI 0.115+
- **ORM**: SQLModel 0.0.22
- **数据库**: PostgreSQL 16 (共用 TechChartPro 数据库)
- **数据源**: Tushare API
- **定时任务**: APScheduler
- **ASGI 服务器**: Uvicorn

## 项目结构

```
backend/
├── main.py                  # FastAPI 主入口
├── models.py                # SQLModel 数据模型
├── database.py              # 数据库连接配置
├── requirements.txt         # Python 依赖
├── .env                     # 环境变量
├── etl/                     # ETL 数据拉取模块
│   ├── tushare_client.py    # Tushare API 封装
│   ├── data_fetcher.py      # 数据拉取逻辑
│   └── data_processor.py    # 数据清洗处理
├── scheduler/               # 定时任务模块
│   └── jobs.py              # 定时任务定义
├── api/                     # API 路由模块
│   ├── stock_view.py        # 个股视图 API
│   ├── holder_view.py       # 股东视图 API
│   └── search.py            # 搜索 API
└── utils/                   # 工具模块
    └── helpers.py           # 工具函数
```

## 安装依赖

推荐使用 `uv` 进行依赖管理:

```bash
cd ~/projects/HolderInsights/backend

# 创建虚拟环境
uv venv
source .venv/bin/activate

# 安装依赖
uv pip install -r requirements.txt
```

## 配置环境变量

编辑 `.env` 文件:

```bash
# Tushare Token
TS_TOKEN=your_token_here

# PostgreSQL 连接
DATABASE_URL=postgresql://techchart_user:techchart_pass_2024@127.0.0.1:3702/techchart

# 服务配置
HOLDER_API_HOST=100.84.99.3  # Tailscale IP
HOLDER_API_PORT=3704

# 定时任务配置
ETL_SCHEDULE_HOUR=20         # 北京时间 20:00
ETL_SCHEDULE_MINUTE=0
```

## 运行服务

### 开发环境

```bash
# 激活虚拟环境
source .venv/bin/activate

# 启动开发服务器(热重载)
python main.py
```

### 生产环境(使用 PM2)

```bash
# 获取 Tailscale IP
TS_IP=$(tailscale ip -4 | head -n1)

# 使用 PM2 启动
pm2 start "python main.py" --name holder-api \
  --interpreter /home/ivan/projects/HolderInsights/backend/.venv/bin/python

# 保存 PM2 配置
pm2 save
```

## API 文档

启动服务后访问:

- **Swagger UI**: http://100.84.99.3:3704/docs
- **ReDoc**: http://100.84.99.3:3704/redoc

## 数据库初始化

首次运行前需要初始化数据库表:

```bash
# 执行初始化脚本
psql -U techchart_user -h 127.0.0.1 -p 3702 -d techchart \
  -f ../init-scripts/init_database.sql

# 导入股东类型字典数据
psql -U techchart_user -h 127.0.0.1 -p 3702 -d techchart \
  -f ../init-scripts/seed_holder_types.sql
```

## API 端点

### 健康检查

- `GET /health` - 健康检查

### 个股视图

- `GET /api/stock/{ts_code}/holders` - 获取个股前十大流通股东
- `GET /api/stock/{ts_code}/end_dates` - 获取个股报告期列表

### 股东视图(待实现)

- `GET /api/holder/{holder_name}/positions` - 获取股东持仓列表
- `GET /api/holder/{holder_name}/summary` - 获取股东持仓汇总

### 搜索(待实现)

- `GET /api/search?q={keyword}&type={stock|holder}` - 搜索股票或股东

## 定时任务

- **触发时间**: 每日北京时间 20:00
- **执行内容**: 拉取当日新增的股东数据(增量更新)
- **数据源**: Tushare `top10_floatholders` 接口

## 开发进度

- [x] 项目结构搭建
- [x] 数据模型定义
- [x] 数据库连接配置
- [x] Tushare API 封装
- [x] 基础 API 路由(个股视图)
- [ ] 股东视图 API
- [ ] 搜索 API
- [ ] ETL 数据拉取逻辑
- [ ] 定时任务调度
- [ ] 错误处理与日志

## 注意事项

1. **数据库 Schema**: 所有表都在 `holder` schema 下,避免与 TechChartPro 冲突
2. **服务绑定**: 必须绑定到 Tailscale IP (100.84.99.3),不要绑定 0.0.0.0
3. **端口使用**: 使用端口 3704,在用户端口范围 (3701-3800) 内
4. **数据更新**: ETL 任务采用增量更新策略,只拉取新增的财报数据

## 相关链接

- [技术栈与架构设计](../TECH_STACK_AND_ARCHITECTURE.md)
- [数据表说明](../数据表说明.md)
- [前端项目](../frontend/README.md)
