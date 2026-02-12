"""
ETL 数据处理模块
清洗、转换数据并入库
"""
import pandas as pd
from datetime import datetime, date
from typing import List, Dict
import logging

from database import get_session
from models import (
    CirculatingShareholder,
    HolderList,
    HolderHold
)
from sqlmodel import select

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataProcessor:
    """
    数据处理类
    负责清洗、转换和入库股东数据
    """

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        清洗数据

        Args:
            df: 原始数据

        Returns:
            清洗后的数据
        """
        if df.empty:
            return df

        logger.info(f"开始清洗数据，原始记录数: {len(df)}")

        # 去除 holder_name 前后空格
        df['holder_name'] = df['holder_name'].str.strip()

        # 去除重复记录（基于主键）
        df = df.drop_duplicates(subset=['ts_code', 'end_date', 'holder_name'], keep='last')

        # 转换日期格式 YYYYMMDD -> YYYY-MM-DD
        df['end_date'] = pd.to_datetime(df['end_date'], format='%Y%m%d').dt.date

        # 处理 holder_type（如果为空，设置为 None）
        if 'holder_type' in df.columns:
            df['holder_type'] = df['holder_type'].replace('', None)

        # 处理数值字段（NaN -> None）
        numeric_cols = ['hold_amount', 'hold_float_ratio', 'hold_change']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = df[col].where(pd.notna(df[col]), None)

        logger.info(f"清洗完成，清洗后记录数: {len(df)}")
        return df

    def save_to_circulatingshareholders(self, df: pd.DataFrame) -> int:
        """
        保存数据到 circulatingshareholders 表

        Args:
            df: 清洗后的数据

        Returns:
            插入的记录数
        """
        if df.empty:
            logger.info("无数据需要保存到 circulatingshareholders 表")
            return 0

        logger.info(f"开始保存数据到 circulatingshareholders 表，记录数: {len(df)}")

        inserted_count = 0
        skipped_count = 0

        with next(get_session()) as session:
            for _, row in df.iterrows():
                # 检查记录是否已存在
                existing = session.exec(
                    select(CirculatingShareholder)
                    .where(CirculatingShareholder.ts_code == row['ts_code'])
                    .where(CirculatingShareholder.end_date == row['end_date'])
                    .where(CirculatingShareholder.holder_name == row['holder_name'])
                ).first()

                if existing:
                    skipped_count += 1
                    continue

                # 创建新记录
                record = CirculatingShareholder(
                    ts_code=row['ts_code'],
                    end_date=row['end_date'],
                    holder_name=row['holder_name'],
                    hold_amount=int(row['hold_amount']) if pd.notna(row['hold_amount']) else None,
                    hold_float_ratio=float(row['hold_float_ratio']) if pd.notna(row['hold_float_ratio']) else None,
                    hold_change=int(row['hold_change']) if pd.notna(row['hold_change']) else None,
                    holder_type=row.get('holder_type'),
                    insert_time=datetime.now()
                )

                session.add(record)
                inserted_count += 1

                # 每 1000 条提交一次
                if inserted_count % 1000 == 0:
                    session.commit()
                    logger.info(f"已插入 {inserted_count} 条记录")

            # 提交剩余记录
            session.commit()

        logger.info(f"circulatingshareholders 表保存完成: 插入 {inserted_count} 条，跳过 {skipped_count} 条")
        return inserted_count

    def update_holderlist(self, df: pd.DataFrame) -> int:
        """
        更新 holderlist 表（股东字典）

        Args:
            df: 包含股东信息的数据

        Returns:
            新增的股东数量
        """
        if df.empty:
            logger.info("无数据需要更新到 holderlist 表")
            return 0

        # 获取所有唯一的股东
        unique_holders = df[['holder_name', 'holder_type']].drop_duplicates('holder_name')
        logger.info(f"开始更新 holderlist 表，唯一股东数: {len(unique_holders)}")

        inserted_count = 0
        updated_count = 0

        with next(get_session()) as session:
            for _, row in unique_holders.iterrows():
                # 检查股东是否已存在
                existing = session.exec(
                    select(HolderList)
                    .where(HolderList.holder_name == row['holder_name'])
                ).first()

                if existing:
                    # 如果已存在，更新 holder_type（如果新数据有值）
                    if pd.notna(row.get('holder_type')) and row['holder_type']:
                        existing.holder_type = row['holder_type']
                        existing.update_time = datetime.now()
                        updated_count += 1
                else:
                    # 创建新股东
                    holder = HolderList(
                        holder_name=row['holder_name'],
                        holder_type=row.get('holder_type'),
                        update_time=datetime.now()
                    )
                    session.add(holder)
                    inserted_count += 1

                # 每 500 条提交一次
                if (inserted_count + updated_count) % 500 == 0:
                    session.commit()

            # 提交剩余记录
            session.commit()

        logger.info(f"holderlist 表更新完成: 新增 {inserted_count} 个股东，更新 {updated_count} 个股东")
        return inserted_count

    def save_to_holderhold(self, df: pd.DataFrame) -> int:
        """
        保存数据到 holderhold 表（股东持仓关系表）

        Args:
            df: 清洗后的数据

        Returns:
            插入的记录数
        """
        if df.empty:
            logger.info("无数据需要保存到 holderhold 表")
            return 0

        logger.info(f"开始保存数据到 holderhold 表，记录数: {len(df)}")

        inserted_count = 0
        skipped_count = 0

        with next(get_session()) as session:
            for _, row in df.iterrows():
                # 检查记录是否已存在
                existing = session.exec(
                    select(HolderHold)
                    .where(HolderHold.holder_name == row['holder_name'])
                    .where(HolderHold.end_date == row['end_date'])
                    .where(HolderHold.ts_code == row['ts_code'])
                ).first()

                if existing:
                    skipped_count += 1
                    continue

                # 创建新记录
                record = HolderHold(
                    holder_name=row['holder_name'],
                    end_date=row['end_date'],
                    ts_code=row['ts_code'],
                    hold_amount=int(row['hold_amount']) if pd.notna(row['hold_amount']) else None,
                    hold_float_ratio=float(row['hold_float_ratio']) if pd.notna(row['hold_float_ratio']) else None,
                    hold_change=int(row['hold_change']) if pd.notna(row['hold_change']) else None,
                    update_time=datetime.now()
                )

                session.add(record)
                inserted_count += 1

                # 每 1000 条提交一次
                if inserted_count % 1000 == 0:
                    session.commit()
                    logger.info(f"已插入 {inserted_count} 条记录")

            # 提交剩余记录
            session.commit()

        logger.info(f"holderhold 表保存完成: 插入 {inserted_count} 条，跳过 {skipped_count} 条")
        return inserted_count

    def process_and_save(self, df: pd.DataFrame) -> Dict[str, int]:
        """
        处理并保存数据到所有相关表

        Args:
            df: 原始数据

        Returns:
            各表的插入记录数统计
        """
        if df.empty:
            logger.warning("无数据需要处理")
            return {
                'circulatingshareholders': 0,
                'holderlist': 0,
                'holderhold': 0
            }

        # 清洗数据
        cleaned_df = self.clean_data(df)

        # 保存到各表
        result = {
            'circulatingshareholders': self.save_to_circulatingshareholders(cleaned_df),
            'holderlist': self.update_holderlist(cleaned_df),
            'holderhold': self.save_to_holderhold(cleaned_df)
        }

        logger.info("=" * 60)
        logger.info("数据处理完成统计:")
        logger.info(f"  circulatingshareholders: 插入 {result['circulatingshareholders']} 条")
        logger.info(f"  holderlist: 新增 {result['holderlist']} 个股东")
        logger.info(f"  holderhold: 插入 {result['holderhold']} 条")
        logger.info("=" * 60)

        return result


if __name__ == "__main__":
    # 测试数据处理
    logger.info("数据处理模块测试")
    processor = DataProcessor()
