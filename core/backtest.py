# core/backtest.py

from pathlib import Path
import pandas as pd


# 交易日志默认目录：项目根目录 / data / trades
LOG_DIR = Path(__file__).resolve().parent.parent / "data" / "trades"
LOG_DIR.mkdir(parents=True, exist_ok=True)


def backtest_with_trades(
    df: pd.DataFrame,
    symbol: str = "UNKNOWN",
    initial_cash: float = 100000.0,
    fee_rate: float = 0.0005,  # 单边手续费，万0.5 举例
    log_to_csv: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    最简单的单标的多头回测：
    - df 需要包含列：close（收盘价）、position（0/1）
    - 满仓进出
    - 手续费按成交金额 * fee_rate
    - 记录每次交易，输出交易日志 DataFrame，并可写入 CSV

    返回:
        result_df: 带 equity / strategy_return 等列的行情+回测结果
        trades_df: 交易日志
    """

    df = df.copy()

    # 排序&保证 index 是时间（保险起见）
    df = df.sort_index()

    # 初始化资金、持仓、净值
    cash = initial_cash
    shares = 0.0
    equity_list = []
    cash_list = []
    shares_list = []
    position_prev = 0.0

    # 交易日志（列表，最后转 DataFrame）
    trade_records = []

    for i, (ts, row) in enumerate(df.iterrows()):
        price = float(row["close"])
        position = float(row["position"])  # 0 或 1

        # —— 检查仓位变化：决定是否交易 ——
        if position_prev == 0 and position == 1:
            # 开仓：从空仓 → 满仓
            # 可用资金全部买入
            # 先不扣费买入数量，再统一扣费用更清晰
            buy_amount = cash
            if buy_amount > 0:
                fee = buy_amount * fee_rate
                net_buy = buy_amount - fee
                shares = net_buy / price
                cash = 0.0

                trade_records.append({
                    "datetime": ts,
                    "symbol": symbol,
                    "side": "BUY",
                    "price": price,
                    "shares": shares,
                    "gross_amount": buy_amount,
                    "fee": fee,
                    "cash_after": cash,
                })

        elif position_prev == 1 and position == 0 and shares > 0:
            # 平仓：满仓 → 空仓
            sell_amount = shares * price
            fee = sell_amount * fee_rate
            net_sell = sell_amount - fee
            cash += net_sell

            trade_records.append({
                "datetime": ts,
                "symbol": symbol,
                "side": "SELL",
                "price": price,
                "shares": shares,
                "gross_amount": sell_amount,
                "fee": fee,
                "cash_after": cash,
            })

            shares = 0.0

        # 计算当日账户总价值
        equity = cash + shares * price
        equity_list.append(equity)
        cash_list.append(cash)
        shares_list.append(shares)

        position_prev = position

    # 把结果写回 df
    df["cash"] = cash_list
    df["shares"] = shares_list
    df["equity"] = equity_list

    # 计算日收益率 & 策略收益率
    df["equity_return"] = df["equity"].pct_change().fillna(0.0)

    # 交易日志 DataFrame
    trades_df = pd.DataFrame(trade_records)
    if not trades_df.empty:
        trades_df = trades_df.sort_values("datetime")

    # 写入 CSV
    if log_to_csv:
        csv_path = LOG_DIR / f"{symbol}_trades.csv"
        trades_df.to_csv(csv_path, index=False, encoding="utf-8-sig")

    return df, trades_df
