from dataclasses import dataclass, field
from typing import List, Dict, Optional

from src.amm.pool import ConstantProductPool
from src.execution.engine import ExecutionEngine
from src.execution.orders import Order, OrderSide
from src.portfolio.account import Portfolio


@dataclass
class BacktestSnapshot:
    timestamp: str
    market_price: float
    pool_spot_price: float
    base_balance: float
    quote_balance: float
    equity: float


@dataclass
class BacktestResult:
    snapshots: List[BacktestSnapshot] = field(default_factory=list)
    trades: List[Dict] = field(default_factory=list)
    final_equity: float = 0.0


class BacktestRunner:
    """
    Minimal backtest runner.

    Assumptions:
    - market_prices are external reference prices for valuation
    - pool is used only for execution simulation
    - simple hard-coded strategy:
        * buy at buy_index
        * sell at sell_index
    """

    def __init__(
        self,
        timestamps: List[str],
        market_prices: List[float],
        pool: ConstantProductPool,
        engine: ExecutionEngine,
        portfolio: Portfolio,
        buy_index: Optional[int] = 1,
        sell_index: Optional[int] = 4,
        buy_amount_quote: float = 10_000.0,
        sell_amount_base: float = 2.0,
    ) -> None:
        if len(timestamps) != len(market_prices):
            raise ValueError("timestamps and market_prices must have the same length.")
        if len(market_prices) == 0:
            raise ValueError("market_prices cannot be empty.")

        self.timestamps = timestamps
        self.market_prices = market_prices
        self.pool = pool
        self.engine = engine
        self.portfolio = portfolio

        self.buy_index = buy_index
        self.sell_index = sell_index
        self.buy_amount_quote = buy_amount_quote
        self.sell_amount_base = sell_amount_base

    def _build_order(self, idx: int) -> Optional[Order]:
        timestamp = self.timestamps[idx]

        if self.buy_index is not None and idx == self.buy_index:
            return Order(
                timestamp=timestamp,
                side=OrderSide.BUY,
                token_in=self.pool.token_y,   # quote token
                token_out=self.pool.token_x,  # base token
                amount_in=self.buy_amount_quote,
            )

        if self.sell_index is not None and idx == self.sell_index:
            return Order(
                timestamp=timestamp,
                side=OrderSide.SELL,
                token_in=self.pool.token_x,   # base token
                token_out=self.pool.token_y,  # quote token
                amount_in=self.sell_amount_base,
            )

        return None

    def run(self) -> BacktestResult:
        result = BacktestResult()

        for idx, market_price in enumerate(self.market_prices):
            timestamp = self.timestamps[idx]

            # 1. Strategy -> order
            order = self._build_order(idx)

            # 2. Execute if there is an order
            if order is not None:
                fill = self.engine.execute(order, self.pool)
                self.portfolio.apply_fill(fill)

            # 3. Snapshot using external market price for valuation
            snapshot = BacktestSnapshot(
                timestamp=timestamp,
                market_price=market_price,
                pool_spot_price=self.pool.get_spot_price_x_in_y(),
                base_balance=self.portfolio.base_balance,
                quote_balance=self.portfolio.quote_balance,
                equity=self.portfolio.get_equity(market_price),
            )
            result.snapshots.append(snapshot)

        result.trades = self.portfolio.trade_history
        result.final_equity = result.snapshots[-1].equity
        return result