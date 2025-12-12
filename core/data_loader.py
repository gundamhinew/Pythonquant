import os
from pathlib import Path

import akshare as ak
import pandas as pd


# 项目根目录下建一个 data/daily 目录
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "daily"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def get_daily_bars(symbol: str,
                   start_date: str = "20180101",
                   end_date: str = "20251231",
                   adjust: str = "qfq") -> pd.DataFrame:
    """
    获取单只 A 股日线数据，带本地 CSV 缓存。
    :param symbol: 股票代码，如 "000001"（不带 sz/sh）
    :param start_date: 起始日期，形如 "20180101"
    :param end_date: 结束日期，形如 "20251231"
    :param adjust: 复权方式，"qfq" 前复权, "hfq" 后复权, "" 不复权
    :return: 标准化后的 DataFrame，index 为 datetime
    """
    csv_path = DATA_DIR / f"{symbol}_{adjust}.csv"

    if csv_path.exists():
        df = pd.read_csv(csv_path)
    else:
        df = ak.stock_zh_a_hist(
            symbol=symbol,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust=adjust,
        )
        # 保存原始结果一份
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")

    # 标准化列名（根据你 df.columns 实际情况调整一次即可）
    rename_map = {
        "日期": "date",
        "开盘": "open",
        "收盘": "close",
        "最高": "high",
        "最低": "low",
        "成交量": "volume",
        "成交额": "amount",
    }
    df = df.rename(columns=rename_map)

    # 只保留我们关心的列，防止后面乱
    keep_cols = ["date", "open", "high", "low", "close", "volume", "amount"]
    df = df[[c for c in keep_cols if c in df.columns]]

    # 类型处理
    df["date"] = pd.to_datetime(df["date"])
    for col in ["open", "high", "low", "close", "volume", "amount"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 删除缺失、排序
    df = df.dropna(subset=["close"])
    df = df.sort_values("date").set_index("date")

    return df
