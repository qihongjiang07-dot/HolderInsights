"""
Tushare API 客户端封装
"""
import tushare as ts
import os
from dotenv import load_dotenv
from typing import Optional
import pandas as pd

load_dotenv()


class TushareClient:
    """
    Tushare API 客户端

    使用示例:
        client = TushareClient()
        df = client.get_top10_floatholders("000001.SZ")
    """

    def __init__(self, token: Optional[str] = None):
        """
        初始化 Tushare 客户端

        Args:
            token: Tushare Token,如果不提供则从环境变量读取
        """
        self.token = token or os.getenv("TS_TOKEN")
        if not self.token:
            raise ValueError("Tushare token is not set. Please set TS_TOKEN in .env file")

        # 设置 token
        ts.set_token(self.token)
        self.pro = ts.pro_api()

    def get_stock_basic(
        self,
        exchange: Optional[str] = None,
        list_status: str = "L"
    ) -> pd.DataFrame:
        """
        获取股票基本信息

        Args:
            exchange: 交易所(SSE上交所, SZSE深交所), 默认全部
            list_status: 上市状态(L上市, D退市, P暂停), 默认L

        Returns:
            DataFrame with columns: ts_code, symbol, name, area, industry, etc.
        """
        return self.pro.stock_basic(
            exchange=exchange,
            list_status=list_status,
            fields="ts_code,symbol,name,area,industry,market,list_date"
        )

    def get_top10_floatholders(
        self,
        ts_code: Optional[str] = None,
        end_date: Optional[str] = None,
        start_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        获取前十大流通股东数据

        Args:
            ts_code: 股票代码(如 "000001.SZ")
            end_date: 报告期(如 "20251231")
            start_date: 报告期开始日期

        Returns:
            DataFrame with columns: ts_code, end_date, holder_name, hold_amount, etc.
        """
        return self.pro.top10_floatholders(
            ts_code=ts_code,
            end_date=end_date,
            start_date=start_date
        )

    def get_latest_end_date(self, ts_code: str) -> Optional[str]:
        """
        获取某只股票最新的财报日期

        Args:
            ts_code: 股票代码

        Returns:
            最新财报日期(YYYYMMDD格式), 如果没有数据则返回None
        """
        df = self.get_top10_floatholders(ts_code=ts_code)
        if df.empty:
            return None
        # 返回最新的 end_date
        return df["end_date"].max()


# 全局单例
_tushare_client: Optional[TushareClient] = None


def get_tushare_client() -> TushareClient:
    """
    获取 Tushare 客户端单例

    Returns:
        TushareClient 实例
    """
    global _tushare_client
    if _tushare_client is None:
        _tushare_client = TushareClient()
    return _tushare_client
