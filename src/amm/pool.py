from dataclasses import dataclass


@dataclass
class SwapQuote:
    amount_in: float
    amount_in_after_fee: float
    amount_out: float
    fee_paid: float
    spot_price_before: float
    spot_price_after: float
    execution_price: float
    slippage_pct: float


class ConstantProductPool:
    """
    Simple x * y = k AMM pool.

    token_x / token_y:
        spot price = reserve_y / reserve_x
        meaning: 1 token_x is worth how many token_y
    """

    def __init__(
        self,
        token_x: str,
        token_y: str,
        reserve_x: float,
        reserve_y: float,
        fee_rate: float = 0.003,
    ) -> None:
        if reserve_x <= 0 or reserve_y <= 0:
            raise ValueError("Pool reserves must be positive.")
        if not (0 <= fee_rate < 1):
            raise ValueError("fee_rate must be in [0, 1).")

        self.token_x = token_x
        self.token_y = token_y
        self.reserve_x = float(reserve_x)
        self.reserve_y = float(reserve_y)
        self.fee_rate = float(fee_rate)

    def get_k(self) -> float:
        return self.reserve_x * self.reserve_y

    def get_spot_price_x_in_y(self) -> float:
        """
        Returns price of 1 token_x in token_y.
        Example: ETH/USDC => how many USDC for 1 ETH
        """
        return self.reserve_y / self.reserve_x

    def get_spot_price_y_in_x(self) -> float:
        """
        Returns price of 1 token_y in token_x.
        """
        return self.reserve_x / self.reserve_y

    def _quote_x_for_y(self, amount_x_in: float) -> SwapQuote:
        if amount_x_in <= 0:
            raise ValueError("amount_x_in must be positive.")

        spot_before = self.get_spot_price_x_in_y()
        fee_paid = amount_x_in * self.fee_rate
        amount_in_after_fee = amount_x_in - fee_paid

        # x increases, y decreases
        new_reserve_x = self.reserve_x + amount_in_after_fee
        k = self.get_k()
        new_reserve_y = k / new_reserve_x

        amount_y_out = self.reserve_y - new_reserve_y
        execution_price = amount_y_out / amount_x_in
        spot_after = new_reserve_y / new_reserve_x
        slippage_pct = (spot_before - execution_price) / spot_before

        return SwapQuote(
            amount_in=amount_x_in,
            amount_in_after_fee=amount_in_after_fee,
            amount_out=amount_y_out,
            fee_paid=fee_paid,
            spot_price_before=spot_before,
            spot_price_after=spot_after,
            execution_price=execution_price,
            slippage_pct=slippage_pct,
        )

    def _quote_y_for_x(self, amount_y_in: float) -> SwapQuote:
        if amount_y_in <= 0:
            raise ValueError("amount_y_in must be positive.")

        # For consistency, execution price here is token_y per token_x
        # so that it is comparable with x-in-y style pricing.
        spot_before = self.get_spot_price_x_in_y()
        fee_paid = amount_y_in * self.fee_rate
        amount_in_after_fee = amount_y_in - fee_paid

        # y increases, x decreases
        new_reserve_y = self.reserve_y + amount_in_after_fee
        k = self.get_k()
        new_reserve_x = k / new_reserve_y

        amount_x_out = self.reserve_x - new_reserve_x

        # execution price in token_y per token_x
        execution_price = amount_y_in / amount_x_out
        spot_after = new_reserve_y / new_reserve_x
        slippage_pct = (execution_price - spot_before) / spot_before

        return SwapQuote(
            amount_in=amount_y_in,
            amount_in_after_fee=amount_in_after_fee,
            amount_out=amount_x_out,
            fee_paid=fee_paid,
            spot_price_before=spot_before,
            spot_price_after=spot_after,
            execution_price=execution_price,
            slippage_pct=slippage_pct,
        )

    def quote_swap_x_for_y(self, amount_x_in: float) -> SwapQuote:
        return self._quote_x_for_y(amount_x_in)

    def quote_swap_y_for_x(self, amount_y_in: float) -> SwapQuote:
        return self._quote_y_for_x(amount_y_in)

    def execute_swap_x_for_y(self, amount_x_in: float) -> SwapQuote:
        quote = self._quote_x_for_y(amount_x_in)
        self.reserve_x += quote.amount_in_after_fee
        self.reserve_y -= quote.amount_out
        return quote

    def execute_swap_y_for_x(self, amount_y_in: float) -> SwapQuote:
        quote = self._quote_y_for_x(amount_y_in)
        self.reserve_y += quote.amount_in_after_fee
        self.reserve_x -= quote.amount_out
        return quote

    def __repr__(self) -> str:
        return (
            f"ConstantProductPool("
            f"{self.token_x}/{self.token_y}, "
            f"reserve_x={self.reserve_x:.6f}, "
            f"reserve_y={self.reserve_y:.6f}, "
            f"fee_rate={self.fee_rate:.4f})"
        )