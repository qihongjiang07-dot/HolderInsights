"""
定时任务调度模块
使用 APScheduler 管理定时任务
"""
import os
import logging
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv

from etl.data_fetcher import DataFetcher
from etl.data_processor import DataProcessor

load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def etl_job():
    """
    ETL 定时任务
    每日拉取增量的股东数据
    """
    logger.info("=" * 80)
    logger.info(f"ETL 任务开始: {datetime.now()}")
    logger.info("=" * 80)

    try:
        # 初始化
        fetcher = DataFetcher()
        processor = DataProcessor()

        # 拉取增量数据
        # 增量模式：只拉取比数据库最新日期更新的数据
        logger.info("开始拉取增量数据...")
        df = fetcher.fetch_all_holders(incremental=True)

        if df.empty:
            logger.info("本次没有新数据需要处理")
        else:
            # 处理并保存数据
            logger.info("开始处理并保存数据...")
            result = processor.process_and_save(df)

            logger.info("=" * 80)
            logger.info("ETL 任务完成")
            logger.info(f"处理统计: {result}")
            logger.info("=" * 80)

    except Exception as e:
        logger.error(f"ETL 任务执行失败: {e}", exc_info=True)

    logger.info(f"ETL 任务结束: {datetime.now()}")


def manual_etl_job(stock_list=None, limit=None):
    """
    手动触发的 ETL 任务（用于测试或初始化数据）

    Args:
        stock_list: 指定股票列表
        limit: 限制拉取数量
    """
    logger.info("=" * 80)
    logger.info(f"手动 ETL 任务开始: {datetime.now()}")
    logger.info("=" * 80)

    try:
        fetcher = DataFetcher()
        processor = DataProcessor()

        # 拉取数据
        logger.info("开始拉取数据...")
        df = fetcher.fetch_all_holders(
            stock_list=stock_list,
            incremental=False,  # 手动任务默认全量拉取
            limit=limit
        )

        if df.empty:
            logger.info("未拉取到数据")
        else:
            # 处理并保存数据
            logger.info("开始处理并保存数据...")
            result = processor.process_and_save(df)

            logger.info("=" * 80)
            logger.info("手动 ETL 任务完成")
            logger.info(f"处理统计: {result}")
            logger.info("=" * 80)

    except Exception as e:
        logger.error(f"手动 ETL 任务执行失败: {e}", exc_info=True)

    logger.info(f"手动 ETL 任务结束: {datetime.now()}")


# 创建全局调度器
scheduler = None


def start_scheduler():
    """
    启动定时任务调度器
    """
    global scheduler

    if scheduler is not None:
        logger.warning("调度器已经在运行")
        return

    # 从环境变量读取配置
    hour = int(os.getenv('ETL_SCHEDULE_HOUR', 20))
    minute = int(os.getenv('ETL_SCHEDULE_MINUTE', 0))

    logger.info("=" * 80)
    logger.info("启动定时任务调度器")
    logger.info(f"调度时间: 每日 {hour:02d}:{minute:02d} (北京时间)")
    logger.info("=" * 80)

    # 创建调度器
    scheduler = BackgroundScheduler(timezone='Asia/Shanghai')

    # 添加定时任务
    scheduler.add_job(
        etl_job,
        trigger=CronTrigger(hour=hour, minute=minute),
        id='daily_etl_job',
        name='每日股东数据拉取任务',
        replace_existing=True
    )

    # 启动调度器
    scheduler.start()
    logger.info("调度器启动成功")

    # 打印下次执行时间
    job = scheduler.get_job('daily_etl_job')
    if job:
        logger.info(f"下次执行时间: {job.next_run_time}")


def stop_scheduler():
    """
    停止定时任务调度器
    """
    global scheduler

    if scheduler is None:
        logger.warning("调度器未运行")
        return

    logger.info("正在停止调度器...")
    scheduler.shutdown(wait=True)
    scheduler = None
    logger.info("调度器已停止")


def get_scheduler_status():
    """
    获取调度器状态

    Returns:
        dict: 调度器状态信息
    """
    if scheduler is None:
        return {
            'running': False,
            'message': '调度器未运行'
        }

    jobs = []
    for job in scheduler.get_jobs():
        jobs.append({
            'id': job.id,
            'name': job.name,
            'next_run_time': str(job.next_run_time) if job.next_run_time else None
        })

    return {
        'running': True,
        'jobs': jobs
    }


if __name__ == "__main__":
    # 测试手动运行 ETL 任务
    logger.info("测试手动运行 ETL 任务（拉取 3 只股票）")

    test_stocks = ['000001.SZ', '600000.SH', '600519.SH']
    manual_etl_job(stock_list=test_stocks)
