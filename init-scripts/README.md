# 数据库初始化脚本

HolderInsights 项目的数据库初始化脚本。

## 脚本说明

### 1. init_database.sql

创建数据库表结构,包括:

- `holder.circulatingshareholders` - 流通股东快照表
- `holder.holderlist` - 股东字典表
- `holder.holderhold` - 股东持仓关系表
- `holder.holder_type_dict` - 股东类型字典表

### 2. seed_holder_types.sql

导入股东类型字典数据,包含14种常见股东类型分类。

## 使用方法

### 前提条件

1. PostgreSQL 已安装并运行
2. 已创建数据库 `techchart`
3. 已创建用户 `techchart_user`

### 执行步骤

#### 1. 创建表结构

```bash
psql -U techchart_user -h 127.0.0.1 -p 3702 -d techchart \
  -f init_database.sql
```

输入密码: `techchart_pass_2024`

#### 2. 导入股东类型数据

```bash
psql -U techchart_user -h 127.0.0.1 -p 3702 -d techchart \
  -f seed_holder_types.sql
```

### 验证安装

```bash
# 连接数据库
psql -U techchart_user -h 127.0.0.1 -p 3702 -d techchart

# 查看 holder schema 下的表
\dt holder.*

# 查看股东类型字典
SELECT * FROM holder.holder_type_dict ORDER BY sort_order;

# 退出
\q
```

## 表结构说明

### circulatingshareholders (流通股东快照表)

```sql
-- 主键: (ts_code, end_date, holder_name)
-- 索引: ts_code, end_date, holder_name
-- 预估数据量: ~55万条
```

**用途**: 存储个股的前十大流通股东数据,支持个股视图查询。

### holderlist (股东字典表)

```sql
-- 主键: holder_name
-- 预估数据量: ~5万条
```

**用途**: 存储所有出现过的股东信息,支持搜索和分类。

### holderhold (股东持仓关系表)

```sql
-- 主键: (holder_name, end_date, ts_code)
-- 索引: holder_name, ts_code, end_date
-- 预估数据量: ~55万条
```

**用途**: 从股东视角存储持仓关系,支持股东视图查询。

### holder_type_dict (股东类型字典表)

```sql
-- 主键: type_code
-- 数据量: 14条
```

**用途**: 定义股东类型分类标准。

## 数据设计原则

1. **只增不改**: 财报数据不可逆,历史快照永久保留
2. **双视图模型**: circulatingshareholders(个股视图) + holderhold(股东视图)
3. **独立Schema**: 使用 `holder` schema,与 TechChartPro 隔离
4. **财报驱动**: 以 `end_date` 为核心,而非交易日

## 重置数据库

如需完全重置(⚠️ 谨慎操作):

```sql
-- 删除整个 schema(包括所有表和数据)
DROP SCHEMA IF EXISTS holder CASCADE;

-- 重新执行初始化脚本
\i init_database.sql
\i seed_holder_types.sql
```

## 注意事项

1. 所有表都在 `holder` schema 下,避免与 TechChartPro 冲突
2. 数据库端口为 3702,需确保 PostgreSQL 在该端口运行
3. 首次执行前请备份现有数据(如有)
4. 生产环境建议使用数据库迁移工具(如 Alembic)管理表结构变更

## 相关链接

- [技术栈与架构设计](../TECH_STACK_AND_ARCHITECTURE.md)
- [数据表说明](../数据表说明.md)
- [后端项目](../backend/README.md)
