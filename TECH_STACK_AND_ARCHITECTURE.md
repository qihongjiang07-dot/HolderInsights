# HolderInsights 技术栈与架构设计

## 📋 项目概述

**项目名称**：HolderInsights（股东揭秘）
**项目定位**：股东持股追踪与投资机会发现平台
**访问地址**：https://ivan.spailab.com/holder（规划中）
**融合计划**：后续与 TechChartPro 项目融合，提供"技术分析+股东追踪"完整解决方案

---

## 🎯 技术栈选择

### 前端技术栈

```
Vue 3.5 + TypeScript + Vite
├── Vite 7.x              构建工具，快速热更新
├── Vue Router 4.x        路由管理
├── Pinia 2.x             状态管理（可选）
├── Ant Design Vue 4.x    UI组件库（Table、Search、Modal等）
├── ECharts 5.x           图表库（后续K线图融合）
├── Axios                 HTTP客户端
└── Day.js                日期处理
```

**选择理由**：
1. ✅ 与 TechChartPro 技术栈完全一致，便于后续融合
2. ✅ Ant Design Vue 提供专业的数据表格和表单组件
3. ✅ ECharts 已在 TechChartPro 中验证，可直接复用K线图组件
4. ✅ TypeScript 提供类型安全，提升代码质量

---

### 后端技术栈

```
Python 3.12 + FastAPI
├── FastAPI              异步Web框架，自动生成API文档
├── SQLModel             ORM，基于Pydantic和SQLAlchemy
├── PostgreSQL 16        关系数据库（与TechChartPro共用）
├── Pandas               数据处理和分析
├── Tushare API          股票数据源（top10_floatholders + stock_basic）
├── APScheduler          定时任务调度（每日20:00拉取数据）
└── Uvicorn              ASGI服务器
```

**选择理由**：
1. ✅ 与 TechChartPro 后端技术栈一致
2. ✅ FastAPI 异步高性能，自动生成Swagger文档
3. ✅ SQLModel 简化ORM操作，类型安全
4. ✅ 共用 PostgreSQL 数据库，降低部署成本

---

### 数据库设计

```sql
-- 数据库名称：techchart（与TechChartPro共用）
-- Schema: holder（独立命名空间，避免冲突）

-- 1. 流通股东快照表（个股视图数据源）
CREATE TABLE holder.circulatingshareholders (
    ts_code VARCHAR(12) NOT NULL,           -- 股票代码 "000001.SZ"
    end_date DATE NOT NULL,                 -- 报告期 "2025-09-30"
    holder_name VARCHAR(200) NOT NULL,      -- 股东名称
    hold_amount BIGINT,                     -- 持股数量（股）
    hold_float_ratio FLOAT,                 -- 占流通股比例（%）
    hold_change BIGINT,                     -- 持股变化（股）
    holder_type VARCHAR(50),                -- 股东类型（映射自字典）
    insert_time TIMESTAMP DEFAULT NOW(),    -- 数据入库时间
    PRIMARY KEY (ts_code, end_date, holder_name)
);

-- 2. 股东字典表（股东列表）
CREATE TABLE holder.holderlist (
    holder_name VARCHAR(200) PRIMARY KEY,   -- 股东名称
    holder_type VARCHAR(50),                -- 股东类型（可人工修正）
    alias VARCHAR(200),                     -- 归一化别名（未来用于合并）
    update_time TIMESTAMP DEFAULT NOW()     -- 更新时间
);

-- 3. 股东持仓关系表（股东视图数据源）
CREATE TABLE holder.holderhold (
    holder_name VARCHAR(200) NOT NULL,      -- 股东名称
    end_date DATE NOT NULL,                 -- 报告期
    ts_code VARCHAR(12) NOT NULL,           -- 股票代码
    hold_amount BIGINT,                     -- 持股数量（股）
    hold_float_ratio FLOAT,                 -- 占流通股比例（%）
    hold_change BIGINT,                     -- 持股变化（股）
    update_time TIMESTAMP DEFAULT NOW(),    -- 更新时间
    PRIMARY KEY (holder_name, end_date, ts_code)
);

-- 4. 股东类型字典表
CREATE TABLE holder.holder_type_dict (
    type_code VARCHAR(50) PRIMARY KEY,      -- 类型代码 "FUND"
    type_name VARCHAR(100),                 -- 类型名称 "公募基金"
    type_name_en VARCHAR(100),              -- 英文名称 "Public Fund"
    description TEXT,                       -- 描述
    sort_order INT DEFAULT 0                -- 排序
);

-- 索引优化
CREATE INDEX idx_cs_ts_code ON holder.circulatingshareholders(ts_code);
CREATE INDEX idx_cs_end_date ON holder.circulatingshareholders(end_date);
CREATE INDEX idx_cs_holder_name ON holder.circulatingshareholders(holder_name);

CREATE INDEX idx_hh_holder_name ON holder.holderhold(holder_name);
CREATE INDEX idx_hh_ts_code ON holder.holderhold(ts_code);
CREATE INDEX idx_hh_end_date ON holder.holderhold(end_date);
```

**设计原则**：
1. **只增不改**：财报数据不可逆，历史快照永久保留
2. **双视图模型**：circulatingshareholders（个股视图） + holderhold（股东视图）
3. **独立Schema**：使用 `holder` schema，与 TechChartPro 的 `public` schema 隔离
4. **财报驱动**：以 `end_date` 为核心，而非交易日

---

## 🏗️ 系统架构

### 整体架构图

```
┌──────────────────────────────────────────────────────┐
│                   用户浏览器                          │
│  https://ivan.spailab.com/holder                    │
└────────────────┬─────────────────────────────────────┘
                 │
                 ↓
┌────────────────────────────────────────────────────┐
│              Cloudflare CDN + 主网关                │
│              (SSL, DDoS防护)                       │
└────────────────┬───────────────────────────────────┘
                 │
                 ↓
┌────────────────────────────────────────────────────┐
│         用户本地 Caddy (:3701)                      │
│  ├─ /holder/*        → Vue前端静态文件              │
│  └─ /holder-api/*    → FastAPI后端 (strip_prefix)  │
└────────────────┬───────────────────────────────────┘
                 │
     ┌───────────┴───────────┐
     ↓                       ↓
┌─────────────┐      ┌──────────────────┐
│  前端静态   │      │  FastAPI后端      │
│  文件目录   │      │  (端口: 370X)     │
│  dist/      │      │  ├─ API路由       │
└─────────────┘      │  ├─ 定时任务      │
                     │  └─ ETL逻辑       │
                     └────────┬──────────┘
                              │
                              ↓
                     ┌─────────────────┐
                     │  PostgreSQL:3702 │
                     │  Schema: holder  │
                     └─────────────────┘
                              ↑
                              │
                     ┌────────┴─────────┐
                     │  Tushare API     │
                     │  (数据源)         │
                     └──────────────────┘
```

---

## 📂 项目目录结构

```
~/projects/HolderInsights/
├── backend/
│   ├── main.py                    # FastAPI主入口，路由定义
│   ├── models.py                  # SQLModel数据模型
│   ├── database.py                # 数据库连接配置
│   ├── etl/
│   │   ├── __init__.py
│   │   ├── tushare_client.py     # Tushare API封装
│   │   ├── data_fetcher.py       # 数据拉取逻辑
│   │   └── data_processor.py     # 数据清洗与处理
│   ├── scheduler/
│   │   ├── __init__.py
│   │   └── jobs.py               # 定时任务（每日20:00）
│   ├── api/
│   │   ├── __init__.py
│   │   ├── stock_view.py         # 个股视图API
│   │   ├── holder_view.py        # 股东视图API
│   │   └── search.py             # 搜索API
│   ├── utils/
│   │   ├── __init__.py
│   │   └── helpers.py            # 工具函数
│   ├── requirements.txt           # Python依赖
│   ├── .env                       # 环境变量（不提交git）
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── main.ts               # Vue入口
│   │   ├── App.vue               # 根组件
│   │   ├── router/
│   │   │   └── index.ts          # 路由配置
│   │   ├── views/
│   │   │   ├── HomeView.vue      # 首页（股东搜索）
│   │   │   ├── StockView.vue     # 个股视图
│   │   │   ├── HolderView.vue    # 股东视图
│   │   │   └── AnalysisView.vue  # 统计分析
│   │   ├── components/
│   │   │   ├── HolderTable.vue   # 股东持仓表格
│   │   │   ├── StockTable.vue    # 个股股东表格
│   │   │   ├── SearchBar.vue     # 搜索栏
│   │   │   └── FavoriteList.vue  # 收藏列表
│   │   ├── utils/
│   │   │   ├── request.ts        # Axios封装
│   │   │   └── storage.ts        # localStorage封装
│   │   ├── types/
│   │   │   └── index.ts          # TypeScript类型定义
│   │   └── assets/
│   │       └── styles/           # 全局样式
│   ├── public/
│   │   └── favicon.ico
│   ├── index.html
│   ├── vite.config.ts            # Vite配置（base: '/holder/'）
│   ├── tsconfig.json
│   ├── package.json
│   └── README.md
│
├── init-scripts/
│   ├── init_database.sql         # 数据库初始化脚本
│   └── seed_holder_types.sql    # 股东类型字典数据
│
├── docker-compose.yml            # PostgreSQL容器配置（可选，可复用TechChartPro）
├── .gitignore
├── 数据表说明.md                 # 已有文档
├── 前端页面说明.png              # 已有设计图
├── TECH_STACK_AND_ARCHITECTURE.md # 本文档
└── README.md                     # 项目说明
```

---

## 🔧 配置文件清单

### 1. 后端环境变量（backend/.env）

```bash
# Tushare Token（与TechChartPro共用）
TS_TOKEN=da09677a8334fde4d1623f775244d52a8e50a15b1f1e0002dd91cb17

# PostgreSQL连接（连接到TechChartPro数据库）
DATABASE_URL=postgresql://techchart_user:techchart_pass_2024@127.0.0.1:3702/techchart

# 服务配置
HOLDER_API_HOST=100.84.99.3  # Tailscale IP
HOLDER_API_PORT=370X         # 待分配端口号（3704-3800范围）

# 定时任务配置
ETL_SCHEDULE_HOUR=20         # 北京时间20:00（UTC 12:00）
ETL_SCHEDULE_MINUTE=0
```

### 2. 前端 Vite 配置（frontend/vite.config.ts）

```typescript
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  base: '/holder/',  // 子路径部署
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    host: '0.0.0.0',
    port: 5174,  // 避免与TechChartPro冲突（5173）
    proxy: {
      '/holder-api': {
        target: 'http://100.84.99.3:370X',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/holder-api/, '')
      }
    }
  },
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
    sourcemap: false,
  }
})
```

### 3. Axios 配置（frontend/src/utils/request.ts）

```typescript
import axios from 'axios'
import type { AxiosInstance, AxiosResponse, AxiosError } from 'axios'

const request: AxiosInstance = axios.create({
  baseURL: '/holder-api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
request.interceptors.request.use(
  config => {
    return config
  },
  error => {
    console.error('Request Error:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  (response: AxiosResponse) => {
    return response.data
  },
  (error: AxiosError) => {
    console.error('Response Error:', error)
    // TODO: 统一错误处理
    return Promise.reject(error)
  }
)

export default request
```

### 4. Caddy 配置（追加到 ~/.config/caddy/Caddyfile）

```caddy
:3701 {
    # ... TechChartPro配置 ...

    # HolderInsights 后端API（去掉 /holder-api 前缀）
    handle /holder-api* {
        uri strip_prefix /holder-api
        reverse_proxy 100.84.99.3:370X
    }

    # HolderInsights 前端静态文件
    handle_path /holder* {
        root * /home/ivan/projects/HolderInsights/frontend/dist

        # JS/CSS 长缓存
        @js_css path *.js *.css
        header @js_css Cache-Control "public, max-age=31536000, immutable"

        # 图片短缓存
        @media path *.png *.jpg *.svg
        header @media Cache-Control "public, max-age=3600"

        # HTML 不缓存
        @html path *.html /
        header @html Cache-Control "no-cache, no-store, must-revalidate"

        # SPA路由回退
        try_files {path} /index.html
        file_server
    }
}
```

---

## 📊 数据流设计

### 1. ETL数据流（每日20:00）

```
定时任务触发（APScheduler）
    ↓
获取今日全市场股票列表（stock_basic）
    ↓
遍历每只股票，调用 top10_floatholders 接口
    ├─ 查询数据库最新 end_date
    ├─ 只拉取 end_date > 最新日期 的数据（增量）
    └─ 如果返回空，跳过该股票
    ↓
数据清洗
    ├─ trim(holder_name)
    ├─ 转换 end_date → DATE
    ├─ 映射 holder_type（通过字典表）
    └─ 过滤无效数据
    ↓
写入 circulatingshareholders 表
    ├─ 唯一键：(ts_code, end_date, holder_name)
    └─ 冲突则跳过（INSERT ... ON CONFLICT DO NOTHING）
    ↓
检测是否出现新 end_date
    ↓ 是
更新 holderlist 表（提取新股东）
    ↓
更新 holderhold 表（聚合持仓关系）
    ├─ GROUP BY holder_name, end_date, ts_code
    └─ 计算 totalhold_amount
    ↓
记录日志，发送通知（可选，使用Apprise）
```

### 2. 前端查询流程

#### 个股视图
```
用户输入股票代码 "000001.SZ"
    ↓
GET /api/stock/{ts_code}/holders?end_date=latest
    ↓
后端查询 circulatingshareholders
    ├─ WHERE ts_code = '000001.SZ'
    ├─ ORDER BY end_date DESC
    └─ 返回最新一期 + 历史若干期
    ↓
前端渲染表格（Ant Design Table）
    ├─ 显示股东名称、持股数、占比、变动
    ├─ 点击股东名称 → 跳转股东视图
    └─ 切换报告期（Tab切换）
```

#### 股东视图
```
用户搜索股东 "中国太平洋人寿保险"
    ↓
GET /api/holder/{holder_name}/positions?end_date=latest
    ↓
后端查询 holderhold
    ├─ WHERE holder_name = '中国太平洋人寿保险'
    ├─ ORDER BY end_date DESC, hold_amount DESC
    └─ 返回最新持仓列表
    ↓
前端渲染表格
    ├─ 显示股票代码、名称、持股数、占比、变动
    ├─ 点击股票 → 跳转个股视图
    └─ 可选：集成 ECharts 饼图展示持仓分布
```

#### 搜索功能
```
用户输入关键词 "中国太平洋"
    ↓
GET /api/search?q=中国太平洋&type=holder
    ↓
后端模糊搜索 holderlist
    ├─ WHERE holder_name LIKE '%中国太平洋%'
    ├─ LIMIT 20
    └─ 返回股东列表
    ↓
前端显示下拉建议（Ant Design AutoComplete）
```

---

## 🚀 开发计划

### Phase 1: 后端基础（第1-2天）
- [x] 数据库表设计与初始化脚本
- [ ] FastAPI项目搭建
- [ ] SQLModel数据模型定义
- [ ] Tushare API封装
- [ ] ETL数据拉取逻辑（单次测试）
- [ ] 基础API路由（个股视图、股东视图）

### Phase 2: 前端基础（第3-4天）
- [ ] Vue 3 + Vite 项目搭建
- [ ] 路由配置（4个主页面）
- [ ] Axios封装与API对接
- [ ] 首页搜索功能
- [ ] 个股视图页面（表格展示）
- [ ] 股东视图页面（表格展示）

### Phase 3: 定时任务（第5天）
- [ ] APScheduler集成
- [ ] 每日20:00定时拉取逻辑
- [ ] 增量更新策略实现
- [ ] 错误处理与重试机制
- [ ] 日志记录

### Phase 4: 功能完善（第6-7天）
- [ ] 收藏功能（localStorage）
- [ ] 统计分析页面（按类型聚合）
- [ ] 数据导出功能（CSV）
- [ ] 加载状态与错误提示
- [ ] 响应式布局优化

### Phase 5: 部署上线（第8天）
- [ ] 生产环境配置
- [ ] Caddy配置更新
- [ ] PM2进程管理
- [ ] 数据库初始化与历史数据回补
- [ ] 性能测试与优化
- [ ] 文档更新

---

## 🔗 与 TechChartPro 融合路径

### 短期融合（1-2周后）
1. **统一导航栏**
   - 在两个项目的顶部添加导航链接
   - TechChartPro: [技术分析] [股东揭秘]
   - HolderInsights: [股东揭秘] [技术分析]

2. **数据联动**
   - 在 TechChartPro 的个股页面，显示"查看股东变化"链接
   - 在 HolderInsights 的个股视图，显示"查看K线图"链接
   - 通过 URL 参数传递股票代码

### 中期融合（1-2月后）
1. **共享组件库**
   - 提取共用组件到 `@/shared/components`
   - 股票搜索框、自选股列表等

2. **统一用户系统**（可选）
   - 实现简单的登录系统
   - 自选股跨项目同步

### 长期融合（3-6月后）
1. **单一应用入口**
   - 合并为一个项目：`StockInsights`
   - 路由结构：
     - `/chart` - 技术分析（原TechChartPro）
     - `/holder` - 股东揭秘（原HolderInsights）
     - `/combined` - 综合分析（K线+股东变化）

2. **综合分析页面**
   - 在K线图下方显示股东变化时间轴
   - 标注重大股东增减持事件
   - 关联分析：股东变化与股价走势的相关性

---

## 🎯 关键指标预估

**开发周期**：7-10天
**代码量**：~2500行（前端1500 + 后端1000）
**数据量**：
  - circulatingshareholders: ~55万条（5466只股票 × 10期 × 10股东）
  - holderlist: ~5万条（去重后的股东数量）
  - holderhold: ~55万条

**性能目标**：
  - 个股视图加载：< 1秒
  - 股东视图加载：< 2秒
  - 搜索响应：< 0.5秒
  - ETL全量更新：< 30分钟

---

## 📝 开发规范

### 代码规范
- Python: PEP 8 + Black格式化
- TypeScript: ESLint + Prettier
- Git提交信息：`feat/fix/docs/refactor: 描述`

### 安全规范
- 数据库仅监听 127.0.0.1
- API服务绑定 Tailscale IP
- 不在代码中硬编码敏感信息
- 使用 .env 管理环境变量

### 性能规范
- 数据库查询添加索引
- API响应数据分页（默认50条/页）
- 前端列表使用虚拟滚动（大量数据）
- 静态资源启用CDN缓存

---

## 📞 项目信息

**项目路径**：`~/projects/HolderInsights/`
**访问地址**：https://ivan.spailab.com/holder（规划中）
**后端端口**：370X（待分配）
**数据库**：127.0.0.1:3702（共用TechChartPro数据库）
**数据库Schema**：holder

**文档创建日期**：2026-01-20
**最后更新**：2026-01-20

---

> HolderInsights 基于成熟的 TechChartPro 技术栈，采用"双视图+财报驱动"的设计理念，为投资者提供专业的股东追踪工具。通过与 TechChartPro 的深度融合，构建"技术分析+基本面分析"的完整投资决策支持系统。🚀
