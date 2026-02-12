-- 股东类型字典数据
-- 插入常见的股东类型分类

SET search_path TO holder, public;

-- 清空现有数据(可选)
TRUNCATE TABLE holder.holder_type_dict CASCADE;

-- 插入股东类型数据
INSERT INTO holder.holder_type_dict (type_code, type_name, type_name_en, description, sort_order) VALUES
    ('PUBLIC_FUND', '公募基金', 'Public Fund', '通过公开发行受益凭证募集资金的证券投资基金', 1),
    ('PRIVATE_FUND', '私募基金', 'Private Fund', '通过非公开方式向特定投资者募集资金的基金', 2),
    ('INSURANCE', '保险机构', 'Insurance', '包括人寿保险、财产保险等保险公司', 3),
    ('SECURITIES', '证券公司', 'Securities Firm', '从事证券交易与投资业务的金融机构', 4),
    ('QFII', '境外机构', 'QFII/Foreign Institution', '合格境外机构投资者及其他境外投资机构', 5),
    ('SOCIAL_SECURITY', '社保基金', 'Social Security Fund', '全国社保基金、地方社保基金、企业年金等', 6),
    ('BANK', '银行', 'Bank', '商业银行、投资银行等银行类金融机构', 7),
    ('TRUST', '信托公司', 'Trust Company', '从事信托业务的金融机构', 8),
    ('CORPORATION', '一般法人', 'Corporation', '一般企业法人股东', 9),
    ('INDIVIDUAL', '个人', 'Individual', '自然人股东', 10),
    ('STATE_OWNED', '国有股东', 'State-Owned', '国资委、财政局等国有资本代表', 11),
    ('VENTURE_CAPITAL', '创投机构', 'Venture Capital', '风险投资、股权投资机构', 12),
    ('EMPLOYEE', '员工持股', 'Employee Stock Ownership', '公司员工持股计划', 13),
    ('OTHER', '其他', 'Other', '其他类型股东', 99)
ON CONFLICT (type_code) DO UPDATE SET
    type_name = EXCLUDED.type_name,
    type_name_en = EXCLUDED.type_name_en,
    description = EXCLUDED.description,
    sort_order = EXCLUDED.sort_order;

-- 显示插入结果
SELECT type_code, type_name, type_name_en, sort_order
FROM holder.holder_type_dict
ORDER BY sort_order;

\echo ''
\echo '✅ 股东类型字典数据导入完成!'
\echo '📊 已导入 14 种股东类型'
