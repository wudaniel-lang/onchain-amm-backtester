from src.amm.pool import ConstantProductPool
from src.execution.engine import ExecutionEngine
from src.portfolio.account import Portfolio
from src.backtest.runner import BacktestRunner


def main():
    # -----------------------------------
    # 1. Fake external market data
    # -----------------------------------
    timestamps = [
        "2026-04-05 09:00:00",
        "2026-04-05 10:00:00",
        "2026-04-05 11:00:00",
        "2026-04-05 12:00:00",
        "2026-04-05 13:00:00",
        "2026-04-05 14:00:00",
    ]

    # External reference prices for valuation
    market_prices = [2000.0, 2005.0, 2010.0, 2008.0, 2015.0, 2020.0]

    # -----------------------------------
    # 2. Initialize system
    # -----------------------------------
    pool = ConstantProductPool(
        token_x="ETH",
        token_y="USDC",
        reserve_x=1000.0,
        reserve_y=2_000_000.0,
        fee_rate=0.003,
    )

    engine = ExecutionEngine(gas_cost_in_quote=5.0)

    portfolio = Portfolio(
        base_token="ETH",
        quote_token="USDC",
        base_balance=0.0,
        quote_balance=20_000.0,
    )

    # Buy at index=1, sell at index=4
    runner = BacktestRunner(
        timestamps=timestamps,
        market_prices=market_prices,
        pool=pool,
        engine=engine,
        portfolio=portfolio,
        buy_index=1,
        sell_index=4,
        buy_amount_quote=10_000.0,
        sell_amount_base=2.0,
    )

    # -----------------------------------
    # 3. Run backtest
    # -----------------------------------
    result = runner.run()

    # -----------------------------------
    # 4. Print results
    # -----------------------------------
    print("=== BACKTEST SNAPSHOTS ===")
    for snap in result.snapshots:
        print(
            {
                "timestamp": snap.timestamp,
                "market_price": round(snap.market_price, 4),
                "pool_spot_price": round(snap.pool_spot_price, 4),
                "base_balance": round(snap.base_balance, 6),
                "quote_balance": round(snap.quote_balance, 6),
                "equity": round(snap.equity, 6),
            }
        )

    print()
    print("=== TRADES ===")
    for trade in result.trades:
        print(trade)

    print()
    print("=== FINAL SUMMARY ===")
    print("Final balances:", portfolio.get_balances())
    print("Final equity:", round(result.final_equity, 6))


if __name__ == "__main__":
    main()