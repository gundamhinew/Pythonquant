import pandas as pd

def add_ma(df: pd.DataFrame, windows=[5, 20]):
    """
    给 df 添加移动平均线
    """
    for w in windows:
        df[f"ma{w}"] = df["close"].rolling(window=w).mean()
    return df
