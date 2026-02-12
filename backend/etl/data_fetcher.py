"""
ETL 数据拉取模块
从 Tushare 拉取前十大流通股东数据
"""
import pandas as pd
from typing import Optional, List
from datetime import datetime, date
import logging

from etl.tushare_client import get_tushare_client
from database import get_session
from models import CirculatingShareholder
from sqlmodel import select

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataFetcher:
    """
    数据拉取类
    负责从 Tushare API 拉取股东数据
    """

    def __init__(self):
        self.client = get_tushare_client()

    def get_all_stocks(self) -> pd.DataFrame:
        """
        获取所有上市股票列表

        Returns:
            DataFrame: 包含所有上市股票的 ts_code
        """
        logger.info("正在获取所有上市股票列表...")
        df = self.client.get_stock_basic(list_status='L')
        logger.info(f"获取到 {len(df)} 只上市股票")
        return df

    def get_latest_end_date_from_db(self, ts_code: str) -> Optional[date]:
        """
        从数据库获取某股票最新的报告期

        Args:
            ts_code: 股票代码

        Returns:
            最新报告期日期，如果没有数据则返回 None
        """
        with next(get_session()) as session:
            statement = (
                select(CirculatingShareholder.end_date)
                .where(CirculatingShareholder.ts_code == ts_code)
                .order_by(CirculatingShareholder.end_date.desc())
                .limit(1)
            )
            result = session.exec(statement).first()
            return result

    def fetch_holders_for_stock(
        self,
        ts_code: str,
        incremental: bool = True
    ) -> pd.DataFrame:
        """
        拉取单只股票的股东数据

        Args:
            ts_code: 股票代码
            incremental: 是否增量拉取（只拉取比数据库最新日期更新的数据）

        Returns:
            DataFrame: 股东数据
        """
        try:
            # 如果是增量模式，获取数据库中最新的报告期
            start_date = None
            if incremental:
                latest_date = self.get_latest_end_date_from_db(ts_code)
                if latest_date:
                    # 将日期转换为 YYYYMMDD 格式
                    start_date = latest_date.strftime('%Y%m%d')
                    logger.debug(f"{ts_code}: 数据库最新报告期 {start_date}，将拉取更新的数据")

            # 从 Tushare 拉取数据
            df = self.client.get_top10_floatholders(
                ts_code=ts_code,
                start_date=start_date
            )

            if df.empty:
                logger.debug(f"{ts_code}: 无新数据")
                return df

            # 如果是增量模式，过滤掉已存在的日期
            if incremental and start_date:
                df = df[df['end_date'] > start_date]

            if not df.empty:
                logger.info(f"{ts_code}: 拉取到 {len(df)} 条新数据")

            return df

        except Exception as e:
            logger.error(f"{ts_code}: 拉取数据失败 - {e}")
            return pd.DataFrame()

    def fetch_all_holders(
        self,
        stock_list: Optional[List[str]] = None,
        incremental: bool = True,
        limit: Optional[int] = None
    ) -> pd.DataFrame:
        """
        拉取所有股票的股东数据

        Args:
            stock_list: 股票代码列表，如果为 None 则拉取所有上市股票
            incremental: 是否增量拉取
            limit: 限制拉取的股票数量（用于测试）

        Returns:
            DataFrame: 合并后的所有股东数据
        """
        # 获取股票列表
        if stock_list is None:
            stocks_df = self.get_all_stocks()
            stock_list = stocks_df['ts_code'].tolist()

        if limit:
            stock_list = stock_list[:limit]

        logger.info(f"开始拉取 {len(stock_list)} 只股票的股东数据...")

        all_data = []
        success_count = 0
        error_count = 0

        for i, ts_code in enumerate(stock_list, 1):
            if i % 100 == 0:
                logger.info(f"进度: {i}/{len(stock_list)} ({i/len(stock_list)*100:.1f}%)")

            df = self.fetch_holders_for_stock(ts_code, incremental=incremental)

            if not df.empty:
                all_data.append(df)
                success_count += 1
            else:
                error_count += 1

            # Tushare 限流：每分钟最多 200 次请求
            # 这里简单处理，实际可以加更复杂的限流逻辑
            import time
            time.sleep(0.3)  # 每次请求间隔 300ms，确保不超过限流

        logger.info(f"拉取完成: 成功 {success_count} 只，无数据/失败 {error_count} 只")

        if all_data:
            result = pd.concat(all_data, ignore_index=True)
            logger.info(f"共拉取到 {len(result)} 条股东数据")
            return result
        else:
            logger.warning("没有拉取到任何数据")
            return pd.DataFrame()


def test_fetch_sample():
    """
    测试函数：拉取几只股票的数据
    """
    fetcher = DataFetcher()

    # 测试拉取前 5 只股票
    logger.info("=" * 60)
    logger.info("测试拉取前 5 只股票的股东数据")
    logger.info("=" * 60)

    test_stocks = ['000001.SZ', '000002.SZ', '600000.SH', '600519.SH', '000858.SZ']
    df = fetcher.fetch_all_holders(stock_list=test_stocks, incremental=False)

    if not df.empty:
        logger.info(f"\n拉取结果:")
        logger.info(f"总记录数: {len(df)}")
        logger.info(f"股票数量: {df['ts_code'].nunique()}")
        logger.info(f"报告期数量: {df['end_date'].nunique()}")
        logger.info(f"\n示例数据:")
        logger.info(df.head(10).to_string())
    else:
        logger.warning("未拉取到数据")


if __name__ == "__main__":
    # 运行测试
    test_fetch_sample()
