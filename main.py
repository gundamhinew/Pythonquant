# main.py

from datetime import datetime

import matplotlib.pyplot as plt

from core.data_loader import get_daily_bars
from core.indicators import add_ma
from core.signals import generate_ma_signal
from core.backtest import backtest_with_trades


def main():
    # ===== 1. 参数设定 =====
    symbol = "000001"            # 标的代码
    start_date = "20180101"      # 回测起始日期，可以自由改
    end_date = "20251231"        # 给大一点没关系
    initial_cash = 100000        # 初始资金

    print(f"[{datetime.now()}] 开始获取数据: {symbol} ...")
    df = get_daily_bars(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        adjust="qfq",
    )

    print(f"[{datetime.now()}] 数据获取完成，样本数: {len(df)}")

    # ===== 2. 添加指标（均线） =====
    df = add_ma(df, windows=[5, 20])

    # ===== 3. 生成策略信号 & 仓位 =====
    df = generate_ma_signal(df, fast=5, slow=20)

    # ===== 4. 回测（带交易日志） =====
    result, trades = backtest_with_trades(
        df,
        symbol=symbol,
        initial_cash=initial_cash,
        fee_rate=0.0005,  # 手续费可调
        log_to_csv=True,
    )

    # ===== 5. 打印回测结果概要 =====
    final_equity = result["equity"].iloc[-1]
    total_return = final_equity / initial_cash - 1

    print("\n===== 回测结果概要 =====")
    print(f"初始资金: {initial_cash:,.2f}")
    print(f"期末资产: {final_equity:,.2f}")
    print(f"总收益率: {total_return:.2%}")
    print(f"交易次数: {len(trades)}")

    # ===== 6. 画净值曲线 + 仓位 =====
    fig, ax1 = plt.subplots(figsize=(12, 6))

    # 净值曲线
    ax1.plot(result.index, result["equity"], label="Equity", linewidth=1.2)
    ax1.set_ylabel("Equity")
    ax1.set_title(f"{symbol} position")
    ax1.grid(True, alpha=0.3)

    # 仓位（0/1），用右轴显示
    ax2 = ax1.twinx()
    ax2.step(result.index, result["position"], where="post", label="Position", alpha=0.4)
    ax2.set_ylabel("Position (0/1)")
    ax2.set_ylim(-0.1, 1.1)

    # 合并图例
    lines_1, labels_1 = ax1.get_legend_handles_labels()
    lines_2, labels_2 = ax2.get_legend_handles_labels()
    ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc="upper left")

    plt.tight_layout()
    plt.show()

    # ===== 7. 提示交易日志位置 =====
    print("\n交易日志 trades DataFrame 前几行：")
    print(trades.head())
    print("\n交易日志 CSV 已写入 data/trades/ 目录（如果有交易发生）。")


if __name__ == "__main__":
    main()
