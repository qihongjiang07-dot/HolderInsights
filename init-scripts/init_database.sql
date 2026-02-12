-- HolderInsights 数据库初始化脚本
-- 数据库: techchart (与 TechChartPro 共用)
-- Schema: holder (独立命名空间)

-- 创建 holder schema
CREATE SCHEMA IF NOT EXISTS holder;

-- 设置搜索路径
SET search_path TO holder, public;

-- =====================================================
-- 1. 流通股东快照表 (个股视图数据源)
-- =====================================================
CREATE TABLE IF NOT EXISTS holder.circulatingshareholders (
    ts_code VARCHAR(12) NOT NULL,           -- 股票代码 "000001.SZ"
    end_date DATE NOT NULL,                 -- 报告期 "2025-09-30"
    holder_name VARCHAR(200) NOT NULL,      -- 股东名称
    hold_amount BIGINT,                     -- 持股数量(股)
    hold_float_ratio FLOAT,                 -- 占流通股比例(%)
    hold_change BIGINT,                     -- 持股变化(股)
    holder_type VARCHAR(50),                -- 股东类型
    insert_time TIMESTAMP DEFAULT NOW(),    -- 数据入库时间
    PRIMARY KEY (ts_code, end_date, holder_name)
);

COMMENT ON TABLE holder.circulatingshareholders IS '流通股东快照表(个股视图数据源)';
COMMENT ON COLUMN holder.circulatingshareholders.ts_code IS '股票代码';
COMMENT ON COLUMN holder.circulatingshareholders.end_date IS '报告期';
COMMENT ON COLUMN holder.circulatingshareholders.holder_name IS '股东名称';
COMMENT ON COLUMN holder.circulatingshareholders.hold_amount IS '持股数量(股)';
COMMENT ON COLUMN holder.circulatingshareholders.hold_float_ratio IS '占流通股比例(%)';
COMMENT ON COLUMN holder.circulatingshareholders.hold_change IS '持股变化(股)';
COMMENT ON COLUMN holder.circulatingshareholders.holder_type IS '股东类型';
COMMENT ON COLUMN holder.circulatingshareholders.insert_time IS '数据入库时间';

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_cs_ts_code ON holder.circulatingshareholders(ts_code);
CREATE INDEX IF NOT EXISTS idx_cs_end_date ON holder.circulatingshareholders(end_date);
CREATE INDEX IF NOT EXISTS idx_cs_holder_name ON holder.circulatingshareholders(holder_name);

-- =====================================================
-- 2. 股东字典表 (股东列表)
-- =====================================================
CREATE TABLE IF NOT EXISTS holder.holderlist (
    holder_name VARCHAR(200) PRIMARY KEY,   -- 股东名称
    holder_type VARCHAR(50),                -- 股东类型(可人工修正)
    alias VARCHAR(200),                     -- 归一化别名(未来用于合并)
    update_time TIMESTAMP DEFAULT NOW()     -- 更新时间
);

COMMENT ON TABLE holder.holderlist IS '股东字典表(股东列表)';
COMMENT ON COLUMN holder.holderlist.holder_name IS '股东名称';
COMMENT ON COLUMN holder.holderlist.holder_type IS '股东类型(可人工修正)';
COMMENT ON COLUMN holder.holderlist.alias IS '归一化别名(未来用于合并)';
COMMENT ON COLUMN holder.holderlist.update_time IS '更新时间';

-- =====================================================
-- 3. 股东持仓关系表 (股东视图数据源)
-- =====================================================
CREATE TABLE IF NOT EXISTS holder.holderhold (
    holder_name VARCHAR(200) NOT NULL,      -- 股东名称
    end_date DATE NOT NULL,                 -- 报告期
    ts_code VARCHAR(12) NOT NULL,           -- 股票代码
    hold_amount BIGINT,                     -- 持股数量(股)
    hold_float_ratio FLOAT,                 -- 占流通股比例(%)
    hold_change BIGINT,                     -- 持股变化(股)
    update_time TIMESTAMP DEFAULT NOW(),    -- 更新时间
    PRIMARY KEY (holder_name, end_date, ts_code)
);

COMMENT ON TABLE holder.holderhold IS '股东持仓关系表(股东视图数据源)';
COMMENT ON COLUMN holder.holderhold.holder_name IS '股东名称';
COMMENT ON COLUMN holder.holderhold.end_date IS '报告期';
COMMENT ON COLUMN holder.holderhold.ts_code IS '股票代码';
COMMENT ON COLUMN holder.holderhold.hold_amount IS '持股数量(股)';
COMMENT ON COLUMN holder.holderhold.hold_float_ratio IS '占流通股比例(%)';
COMMENT ON COLUMN holder.holderhold.hold_change IS '持股变化(股)';
COMMENT ON COLUMN holder.holderhold.update_time IS '更新时间';

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_hh_holder_name ON holder.holderhold(holder_name);
CREATE INDEX IF NOT EXISTS idx_hh_ts_code ON holder.holderhold(ts_code);
CREATE INDEX IF NOT EXISTS idx_hh_end_date ON holder.holderhold(end_date);

-- =====================================================
-- 4. 股东类型字典表
-- =====================================================
CREATE TABLE IF NOT EXISTS holder.holder_type_dict (
    type_code VARCHAR(50) PRIMARY KEY,      -- 类型代码 "FUND"
    type_name VARCHAR(100),                 -- 类型名称 "公募基金"
    type_name_en VARCHAR(100),              -- 英文名称 "Public Fund"
    description TEXT,                       -- 描述
    sort_order INT DEFAULT 0                -- 排序
);

COMMENT ON TABLE holder.holder_type_dict IS '股东类型字典表';
COMMENT ON COLUMN holder.holder_type_dict.type_code IS '类型代码';
COMMENT ON COLUMN holder.holder_type_dict.type_name IS '类型名称';
COMMENT ON COLUMN holder.holder_type_dict.type_name_en IS '英文名称';
COMMENT ON COLUMN holder.holder_type_dict.description IS '描述';
COMMENT ON COLUMN holder.holder_type_dict.sort_order IS '排序';

-- =====================================================
-- 完成
-- =====================================================
\echo '✅ HolderInsights 数据库表创建完成!'
\echo '📊 Schema: holder'
\echo '📋 Tables:'
\echo '  - circulatingshareholders (流通股东快照表)'
\echo '  - holderlist (股东字典表)'
\echo '  - holderhold (股东持仓关系表)'
\echo '  - holder_type_dict (股东类型字典表)'
\echo ''
\echo '下一步: 执行 seed_holder_types.sql 导入股东类型数据'
