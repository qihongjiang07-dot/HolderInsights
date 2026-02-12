"""
股东视图 API 路由
"""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session, select, func
from typing import Optional
from datetime import date

from database import get_session
from models import (
    HolderHold,
    HolderList,
    HolderPositionResponse,
    HolderDetailResponse
)

router = APIRouter()


@router.get("/{holder_name}/positions", response_model=HolderDetailResponse)
async def get_holder_positions(
    holder_name: str,
    end_date: Optional[str] = Query(None, description="报告期(YYYY-MM-DD), 默认最新一期"),
    session: Session = Depends(get_session)
):
    """
    获取股东的持仓列表

    Args:
        holder_name: 股东名称(URL编码)
        end_date: 报告期(可选), 如果不提供则查询最新一期

    Returns:
        股东持仓列表及汇总信息
    """
    # 如果没有指定 end_date,查询最新一期
    if end_date is None:
        statement = (
            select(HolderHold.end_date)
            .where(HolderHold.holder_name == holder_name)
            .order_by(HolderHold.end_date.desc())
            .limit(1)
        )
        result = session.exec(statement).first()
        if result is None:
            raise HTTPException(status_code=404, detail=f"Holder '{holder_name}' not found")
        end_date = result

    # 查询指定报告期的持仓数据
    statement = (
        select(HolderHold)
        .where(HolderHold.holder_name == holder_name)
        .where(HolderHold.end_date == end_date)
        .order_by(HolderHold.hold_amount.desc())
    )
    positions = session.exec(statement).all()

    if not positions:
        raise HTTPException(
            status_code=404,
            detail=f"No position data found for holder '{holder_name}' at {end_date}"
        )

    # 查询股东类型
    holder_info_statement = select(HolderList).where(HolderList.holder_name == holder_name)
    holder_info = session.exec(holder_info_statement).first()
    holder_type = holder_info.holder_type if holder_info else None

    # 构造响应
    position_list = [
        HolderPositionResponse(
            ts_code=p.ts_code,
            end_date=p.end_date,
            hold_amount=p.hold_amount,
            hold_float_ratio=p.hold_float_ratio,
            hold_change=p.hold_change
        )
        for p in positions
    ]

    # 计算总持股数
    total_hold_amount = sum(p.hold_amount for p in positions if p.hold_amount)

    return HolderDetailResponse(
        holder_name=holder_name,
        holder_type=holder_type,
        positions=position_list,
        total_positions=len(position_list),
        total_hold_amount=total_hold_amount
    )


@router.get("/{holder_name}/end_dates")
async def get_holder_end_dates(
    holder_name: str,
    session: Session = Depends(get_session)
):
    """
    获取股东的所有报告期列表

    Args:
        holder_name: 股东名称

    Returns:
        报告期列表(降序排列)
    """
    statement = (
        select(HolderHold.end_date)
        .where(HolderHold.holder_name == holder_name)
        .distinct()
        .order_by(HolderHold.end_date.desc())
    )
    end_dates = session.exec(statement).all()

    if not end_dates:
        raise HTTPException(status_code=404, detail=f"Holder '{holder_name}' not found")

    return {
        "holder_name": holder_name,
        "end_dates": [str(d) for d in end_dates],
        "count": len(end_dates)
    }


@router.get("/{holder_name}/summary")
async def get_holder_summary(
    holder_name: str,
    session: Session = Depends(get_session)
):
    """
    获取股东持仓汇总统计

    Args:
        holder_name: 股东名称

    Returns:
        股东持仓汇总信息
    """
    # 查询股东信息
    holder_info_statement = select(HolderList).where(HolderList.holder_name == holder_name)
    holder_info = session.exec(holder_info_statement).first()

    if not holder_info:
        raise HTTPException(status_code=404, detail=f"Holder '{holder_name}' not found")

    # 查询最新一期数据
    latest_end_date_statement = (
        select(HolderHold.end_date)
        .where(HolderHold.holder_name == holder_name)
        .order_by(HolderHold.end_date.desc())
        .limit(1)
    )
    latest_end_date = session.exec(latest_end_date_statement).first()

    if not latest_end_date:
        raise HTTPException(
            status_code=404,
            detail=f"No position data found for holder '{holder_name}'"
        )

    # 统计最新一期的持仓数量
    position_count_statement = (
        select(func.count())
        .select_from(HolderHold)
        .where(HolderHold.holder_name == holder_name)
        .where(HolderHold.end_date == latest_end_date)
    )
    position_count = session.exec(position_count_statement).one()

    # 统计最新一期的总持股数
    total_amount_statement = (
        select(func.sum(HolderHold.hold_amount))
        .where(HolderHold.holder_name == holder_name)
        .where(HolderHold.end_date == latest_end_date)
    )
    total_amount = session.exec(total_amount_statement).one()

    # 统计历史报告期数量
    end_date_count_statement = (
        select(func.count(func.distinct(HolderHold.end_date)))
        .where(HolderHold.holder_name == holder_name)
    )
    end_date_count = session.exec(end_date_count_statement).one()

    return {
        "holder_name": holder_name,
        "holder_type": holder_info.holder_type,
        "latest_end_date": str(latest_end_date),
        "current_position_count": position_count,
        "current_total_amount": total_amount or 0,
        "historical_periods": end_date_count
    }
