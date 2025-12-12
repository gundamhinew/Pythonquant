# core/signals.py

import pandas as pd
from core.indicators import add_ma

def generate_ma_signal(df: pd.DataFrame, fast=5, slow=20):
    """
    基于均线的简单策略：
    MA(fast) 上穿 MA(slow) → 持仓（signal = 1）
    MA(fast) 下穿 MA(slow) → 空仓（signal = 0）
    """

    # 如果还没算过 MA，就先加上
    fast_col = f"ma{fast}"
    slow_col = f"ma{slow}"

    if fast_col not in df.columns or slow_col not in df.columns:
        df = add_ma(df, windows=[fast, slow])

    # 初始化 signal
    df["signal"] = 0

    df.loc[df[fast_col] > df[slow_col], "signal"] = 1
    # 简化版策略：只区分持仓(1) / 空仓(0)

    # position = 当日要持有的仓位（用昨日信号避免“未来函数”）
    df["position"] = df["signal"].shift(1).fillna(0)

    return df
