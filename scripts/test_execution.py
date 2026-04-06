from src.amm.pool import ConstantProductPool
from src.execution.engine import ExecutionEngine
from src.execution.orders import Order, OrderSide
from src.portfolio.account import Portfolio


def main():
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

    print("=== Initial Portfolio ===")
    print(portfolio)
    print("Initial equity:", portfolio.get_equity(pool.get_spot_price_x_in_y()))
    print()

    buy_order = Order(
        timestamp="2026-04-05 10:00:00",
        side=OrderSide.BUY,
        token_in="USDC",
        token_out="ETH",
        amount_in=10_000.0,
    )

    buy_fill = engine.execute(buy_order, pool)
    portfolio.apply_fill(buy_fill)

    print("=== After BUY ===")
    print("Fill:", buy_fill)
    print("Portfolio:", portfolio)
    print("Balances:", portfolio.get_balances())
    print("Equity:", portfolio.get_equity(pool.get_spot_price_x_in_y()))
    print()

    sell_order = Order(
        timestamp="2026-04-05 11:00:00",
        side=OrderSide.SELL,
        token_in="ETH",
        token_out="USDC",
        amount_in=2.0,
    )

    sell_fill = engine.execute(sell_order, pool)
    portfolio.apply_fill(sell_fill)

    print("=== After SELL ===")
    print("Fill:", sell_fill)
    print("Portfolio:", portfolio)
    print("Balances:", portfolio.get_balances())
    print("Equity:", portfolio.get_equity(pool.get_spot_price_x_in_y()))
    print()

    print("=== Trade History ===")
    for trade in portfolio.trade_history:
        print(trade)


if __name__ == "__main__":
    main()