from src.amm.pool import ConstantProductPool
from src.execution.fills import FillResult
from src.execution.orders import Order, OrderSide


class ExecutionEngine:
    def __init__(self, gas_cost_in_quote: float = 5.0) -> None:
        if gas_cost_in_quote < 0:
            raise ValueError("gas_cost_in_quote must be non-negative.")
        self.gas_cost_in_quote = float(gas_cost_in_quote)

    def execute(self, order: Order, pool: ConstantProductPool) -> FillResult:
        """
        Assumptions:
        - BUY means spend quote asset (token_y) to buy base asset (token_x)
        - SELL means spend base asset (token_x) to receive quote asset (token_y)
        - gas is charged in quote token
        """
        if order.amount_in <= 0:
            raise ValueError("Order amount_in must be positive.")

        if order.side == OrderSide.BUY:
            # Spend token_y to buy token_x
            if order.token_in != pool.token_y or order.token_out != pool.token_x:
                raise ValueError(
                    f"BUY order must be {pool.token_y} -> {pool.token_x}, "
                    f"got {order.token_in} -> {order.token_out}"
                )

            quote = pool.execute_swap_y_for_x(order.amount_in)

        elif order.side == OrderSide.SELL:
            # Spend token_x to receive token_y
            if order.token_in != pool.token_x or order.token_out != pool.token_y:
                raise ValueError(
                    f"SELL order must be {pool.token_x} -> {pool.token_y}, "
                    f"got {order.token_in} -> {order.token_out}"
                )

            quote = pool.execute_swap_x_for_y(order.amount_in)

        else:
            raise ValueError(f"Unsupported order side: {order.side}")

        return FillResult(
            timestamp=order.timestamp,
            side=order.side.value,
            token_in=order.token_in,
            token_out=order.token_out,
            amount_in=order.amount_in,
            amount_out=quote.amount_out,
            execution_price=quote.execution_price,
            fee_paid=quote.fee_paid,
            gas_paid=self.gas_cost_in_quote,
            slippage_pct=quote.slippage_pct,
        )