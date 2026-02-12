"""
搜索 API 路由
"""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session, select, or_, func
from typing import Literal

from database import get_session
from models import CirculatingShareholder, HolderList

router = APIRouter()


@router.get("/")
async def search(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    type: Literal["stock", "holder", "all"] = Query("all", description="搜索类型"),
    limit: int = Query(10, ge=1, le=50, description="返回结果数量限制"),
    session: Session = Depends(get_session)
):
    """
    全局搜索接口

    Args:
        q: 搜索关键词
        type: 搜索类型(stock=股票, holder=股东, all=全部)
        limit: 返回结果数量限制

    Returns:
        搜索结果列表
    """
    results = {
        "query": q,
        "stocks": [],
        "holders": []
    }

    # 搜索股票
    if type in ["stock", "all"]:
        # 从 CirculatingShareholder 表中获取唯一的股票代码
        stock_statement = (
            select(CirculatingShareholder.ts_code)
            .where(
                or_(
                    CirculatingShareholder.ts_code.contains(q.upper()),
                    CirculatingShareholder.ts_code.contains(q.lower())
                )
            )
            .distinct()
            .limit(limit)
        )
        stock_codes = session.exec(stock_statement).all()
        results["stocks"] = [{"ts_code": code} for code in stock_codes]

    # 搜索股东
    if type in ["holder", "all"]:
        holder_statement = (
            select(HolderList)
            .where(HolderList.holder_name.contains(q))
            .limit(limit)
        )
        holders = session.exec(holder_statement).all()
        results["holders"] = [
            {
                "holder_name": h.holder_name,
                "holder_type": h.holder_type
            }
            for h in holders
        ]

    return results


@router.get("/stocks")
async def search_stocks(
    q: str = Query(..., min_length=1, description="股票代码或名称关键词"),
    limit: int = Query(10, ge=1, le=50, description="返回结果数量限制"),
    session: Session = Depends(get_session)
):
    """
    搜索股票

    Args:
        q: 股票代码或名称关键词
        limit: 返回结果数量限制

    Returns:
        股票代码列表
    """
    # 从 CirculatingShareholder 表中获取唯一的股票代码
    statement = (
        select(CirculatingShareholder.ts_code)
        .where(
            or_(
                CirculatingShareholder.ts_code.contains(q.upper()),
                CirculatingShareholder.ts_code.contains(q.lower())
            )
        )
        .distinct()
        .limit(limit)
    )
    stock_codes = session.exec(statement).all()

    return {
        "query": q,
        "results": [{"ts_code": code, "label": code} for code in stock_codes],
        "count": len(stock_codes)
    }


@router.get("/holders")
async def search_holders(
    q: str = Query(..., min_length=1, description="股东名称关键词"),
    limit: int = Query(10, ge=1, le=50, description="返回结果数量限制"),
    session: Session = Depends(get_session)
):
    """
    搜索股东

    Args:
        q: 股东名称关键词
        limit: 返回结果数量限制

    Returns:
        股东列表
    """
    statement = (
        select(HolderList)
        .where(HolderList.holder_name.contains(q))
        .limit(limit)
    )
    holders = session.exec(statement).all()

    return {
        "query": q,
        "results": [
            {
                "holder_name": h.holder_name,
                "holder_type": h.holder_type,
                "label": h.holder_name
            }
            for h in holders
        ],
        "count": len(holders)
    }


@router.get("/suggestions")
async def get_search_suggestions(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    type: Literal["stock", "holder"] = Query("stock", description="搜索类型"),
    limit: int = Query(5, ge=1, le=20, description="返回结果数量限制"),
    session: Session = Depends(get_session)
):
    """
    获取搜索建议(用于自动完成)

    Args:
        q: 搜索关键词
        type: 搜索类型
        limit: 返回结果数量限制

    Returns:
        搜索建议列表
    """
    if type == "stock":
        statement = (
            select(CirculatingShareholder.ts_code)
            .where(
                or_(
                    CirculatingShareholder.ts_code.contains(q.upper()),
                    CirculatingShareholder.ts_code.contains(q.lower())
                )
            )
            .distinct()
            .limit(limit)
        )
        results = session.exec(statement).all()
        return [{"value": code, "label": code} for code in results]

    elif type == "holder":
        statement = (
            select(HolderList.holder_name)
            .where(HolderList.holder_name.contains(q))
            .limit(limit)
        )
        results = session.exec(statement).all()
        return [{"value": name, "label": name} for name in results]

    return []
