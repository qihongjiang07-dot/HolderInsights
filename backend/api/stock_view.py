"""
个股视图 API 路由
"""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session, select
from typing import Optional
from datetime import date

from database import get_session
from models import CirculatingShareholder, StockHolderResponse, HolderResponse

router = APIRouter()


@router.get("/{ts_code}/holders", response_model=StockHolderResponse)
async def get_stock_holders(
    ts_code: str,
    end_date: Optional[str] = Query(None, description="报告期(YYYY-MM-DD), 默认最新一期"),
    session: Session = Depends(get_session)
):
    """
    获取个股的前十大流通股东数据

    Args:
        ts_code: 股票代码(如 000001.SZ)
        end_date: 报告期(可选), 如果不提供则查询最新一期

    Returns:
        股东列表及统计信息
    """
    # 如果没有指定 end_date,查询最新一期
    if end_date is None:
        statement = (
            select(CirculatingShareholder.end_date)
            .where(CirculatingShareholder.ts_code == ts_code)
            .order_by(CirculatingShareholder.end_date.desc())
            .limit(1)
        )
        result = session.exec(statement).first()
        if result is None:
            raise HTTPException(status_code=404, detail=f"Stock {ts_code} not found")
        end_date = result

    # 查询指定报告期的股东数据
    statement = (
        select(CirculatingShareholder)
        .where(CirculatingShareholder.ts_code == ts_code)
        .where(CirculatingShareholder.end_date == end_date)
        .order_by(CirculatingShareholder.hold_amount.desc())
    )
    holders = session.exec(statement).all()

    if not holders:
        raise HTTPException(
            status_code=404,
            detail=f"No holder data found for {ts_code} at {end_date}"
        )

    # 构造响应
    holder_list = [
        HolderResponse(
            holder_name=h.holder_name,
            holder_type=h.holder_type,
            hold_amount=h.hold_amount,
            hold_float_ratio=h.hold_float_ratio,
            hold_change=h.hold_change,
            end_date=h.end_date
        )
        for h in holders
    ]

    return StockHolderResponse(
        ts_code=ts_code,
        end_date=holders[0].end_date,
        holders=holder_list,
        total_count=len(holder_list)
    )


@router.get("/{ts_code}/end_dates")
async def get_stock_end_dates(
    ts_code: str,
    session: Session = Depends(get_session)
):
    """
    获取个股的所有报告期列表

    Args:
        ts_code: 股票代码

    Returns:
        报告期列表(降序排列)
    """
    statement = (
        select(CirculatingShareholder.end_date)
        .where(CirculatingShareholder.ts_code == ts_code)
        .distinct()
        .order_by(CirculatingShareholder.end_date.desc())
    )
    end_dates = session.exec(statement).all()

    if not end_dates:
        raise HTTPException(status_code=404, detail=f"Stock {ts_code} not found")

    return {
        "ts_code": ts_code,
        "end_dates": [str(d) for d in end_dates],
        "count": len(end_dates)
    }
