"""
SQLModel 数据模型定义
"""
from sqlmodel import SQLModel, Field
from datetime import date, datetime
from typing import Optional


class CirculatingShareholder(SQLModel, table=True):
    """
    流通股东快照表 (个股视图数据源)
    Schema: holder.circulatingshareholders
    """
    __tablename__ = "circulatingshareholders"
    __table_args__ = {"schema": "holder"}

    ts_code: str = Field(max_length=12, primary_key=True, description="股票代码 000001.SZ")
    end_date: date = Field(primary_key=True, description="报告期 2025-09-30")
    holder_name: str = Field(max_length=200, primary_key=True, description="股东名称")
    hold_amount: Optional[int] = Field(default=None, description="持股数量(股)")
    hold_float_ratio: Optional[float] = Field(default=None, description="占流通股比例(%)")
    hold_change: Optional[int] = Field(default=None, description="持股变化(股)")
    holder_type: Optional[str] = Field(max_length=50, default=None, description="股东类型")
    insert_time: datetime = Field(default_factory=datetime.now, description="数据入库时间")


class HolderList(SQLModel, table=True):
    """
    股东字典表 (股东列表)
    Schema: holder.holderlist
    """
    __tablename__ = "holderlist"
    __table_args__ = {"schema": "holder"}

    holder_name: str = Field(max_length=200, primary_key=True, description="股东名称")
    holder_type: Optional[str] = Field(max_length=50, default=None, description="股东类型(可人工修正)")
    alias: Optional[str] = Field(max_length=200, default=None, description="归一化别名(未来用于合并)")
    update_time: datetime = Field(default_factory=datetime.now, description="更新时间")


class HolderHold(SQLModel, table=True):
    """
    股东持仓关系表 (股东视图数据源)
    Schema: holder.holderhold
    """
    __tablename__ = "holderhold"
    __table_args__ = {"schema": "holder"}

    holder_name: str = Field(max_length=200, primary_key=True, description="股东名称")
    end_date: date = Field(primary_key=True, description="报告期")
    ts_code: str = Field(max_length=12, primary_key=True, description="股票代码")
    hold_amount: Optional[int] = Field(default=None, description="持股数量(股)")
    hold_float_ratio: Optional[float] = Field(default=None, description="占流通股比例(%)")
    hold_change: Optional[int] = Field(default=None, description="持股变化(股)")
    update_time: datetime = Field(default_factory=datetime.now, description="更新时间")


class HolderTypeDict(SQLModel, table=True):
    """
    股东类型字典表
    Schema: holder.holder_type_dict
    """
    __tablename__ = "holder_type_dict"
    __table_args__ = {"schema": "holder"}

    type_code: str = Field(max_length=50, primary_key=True, description="类型代码 FUND")
    type_name: Optional[str] = Field(max_length=100, default=None, description="类型名称 公募基金")
    type_name_en: Optional[str] = Field(max_length=100, default=None, description="英文名称 Public Fund")
    description: Optional[str] = Field(default=None, description="描述")
    sort_order: int = Field(default=0, description="排序")


# ===== API 响应模型 =====

class HolderResponse(SQLModel):
    """股东信息响应模型"""
    holder_name: str
    holder_type: Optional[str] = None
    hold_amount: Optional[int] = None
    hold_float_ratio: Optional[float] = None
    hold_change: Optional[int] = None
    end_date: date


class StockHolderResponse(SQLModel):
    """个股股东列表响应模型"""
    ts_code: str
    end_date: date
    holders: list[HolderResponse]
    total_count: int


class HolderPositionResponse(SQLModel):
    """股东持仓响应模型"""
    ts_code: str
    end_date: date
    hold_amount: Optional[int] = None
    hold_float_ratio: Optional[float] = None
    hold_change: Optional[int] = None


class HolderDetailResponse(SQLModel):
    """股东详情响应模型"""
    holder_name: str
    holder_type: Optional[str] = None
    positions: list[HolderPositionResponse]
    total_positions: int
    total_hold_amount: Optional[int] = None
