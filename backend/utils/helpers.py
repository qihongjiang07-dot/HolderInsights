"""
工具函数
"""
from datetime import datetime, date
from typing import Optional


def format_date(d: Optional[date]) -> Optional[str]:
    """
    将日期格式化为字符串

    Args:
        d: date 对象

    Returns:
        YYYY-MM-DD 格式的字符串
    """
    if d is None:
        return None
    return d.strftime("%Y-%m-%d")


def parse_date(s: Optional[str]) -> Optional[date]:
    """
    解析日期字符串

    Args:
        s: YYYY-MM-DD 或 YYYYMMDD 格式的字符串

    Returns:
        date 对象
    """
    if not s:
        return None

    # 移除所有非数字字符
    s_clean = "".join(c for c in s if c.isdigit())

    if len(s_clean) == 8:  # YYYYMMDD
        return datetime.strptime(s_clean, "%Y%m%d").date()
    else:
        return datetime.strptime(s, "%Y-%m-%d").date()


def format_amount(amount: Optional[int]) -> str:
    """
    格式化持股数量

    Args:
        amount: 持股数量(股)

    Returns:
        格式化后的字符串,如 "1,234,567"
    """
    if amount is None:
        return "-"
    return f"{amount:,}"


def format_ratio(ratio: Optional[float]) -> str:
    """
    格式化持股比例

    Args:
        ratio: 持股比例(%)

    Returns:
        格式化后的字符串,如 "12.34%"
    """
    if ratio is None:
        return "-"
    return f"{ratio:.2f}%"


def normalize_holder_name(name: str) -> str:
    """
    归一化股东名称(去除首尾空格)

    Args:
        name: 股东名称

    Returns:
        归一化后的股东名称
    """
    return name.strip()


def classify_holder_type(holder_name: str) -> str:
    """
    根据股东名称推断股东类型(简单规则)

    Args:
        holder_name: 股东名称

    Returns:
        股东类型代码
    """
    name = holder_name.lower()

    # 公募基金
    if "基金" in name and any(x in name for x in ["公司", "管理", "投资"]):
        return "PUBLIC_FUND"

    # 私募基金
    if any(x in name for x in ["私募", "合伙企业", "有限合伙"]):
        return "PRIVATE_FUND"

    # 保险
    if any(x in name for x in ["保险", "人寿", "财险"]):
        return "INSURANCE"

    # 证券公司
    if any(x in name for x in ["证券", "券商"]):
        return "SECURITIES"

    # QFII
    if any(x in name for x in ["qfii", "qualified foreign", "morgan", "goldman"]):
        return "QFII"

    # 社保
    if any(x in name for x in ["社保", "养老"]):
        return "SOCIAL_SECURITY"

    # 个人(含"先生"、"女士"等)
    if any(x in name for x in ["先生", "女士", "个人"]):
        return "INDIVIDUAL"

    # 公司
    if any(x in name for x in ["有限公司", "股份公司", "集团"]):
        return "CORPORATION"

    # 其他
    return "OTHER"
