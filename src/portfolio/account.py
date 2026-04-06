from dataclasses import dataclass, field
from typing import List, Dict

from src.execution.fills import FillResult


@dataclass
class Portfolio:
    """
    Simple two-asset portfolio for AMM backtesting.

    Assumptions:
    - base_token: e.g. ETH
    - quote_token: e.g. USDC
    - gas is always charged in quote token
    """
    base_token: str
    quote_token: str
    base_balance: float = 0.0
    quote_balance: float = 0.0
    trade_history: List[Dict] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.base_balance < 0 or self.quote_balance < 0:
            raise ValueError("Initial balances must be non-negative.")

    def apply_fill(self, fill: FillResult) -> None:
        """
        Apply a completed trade to the portfolio.

        Rules:
        - token_in decreases by amount_in
        - token_out increases by amount_out
        - gas is deducted from quote balance
        """
        if fill.amount_in <= 0:
            raise ValueError("fill.amount_in must be positive.")
        if fill.amount_out <= 0:
            raise ValueError("fill.amount_out must be positive.")

        # Deduct input token
        if fill.token_in == self.base_token:
            if self.base_balance < fill.amount_in:
                raise ValueError(
                    f"Insufficient {self.base_token} balance: "
                    f"have {self.base_balance}, need {fill.amount_in}"
                )
            self.base_balance -= fill.amount_in

        elif fill.token_in == self.quote_token:
            if self.quote_balance < fill.amount_in + fill.gas_paid:
                raise ValueError(
                    f"Insufficient {self.quote_token} balance: "
                    f"have {self.quote_balance}, need at least {fill.amount_in + fill.gas_paid}"
                )
            self.quote_balance -= fill.amount_in

        else:
            raise ValueError(f"Unknown token_in: {fill.token_in}")

        # Add output token
        if fill.token_out == self.base_token:
            self.base_balance += fill.amount_out

        elif fill.token_out == self.quote_token:
            self.quote_balance += fill.amount_out

        else:
            raise ValueError(f"Unknown token_out: {fill.token_out}")

        # Deduct gas in quote token
        if self.quote_balance < fill.gas_paid:
            raise ValueError(
                f"Insufficient {self.quote_token} balance to pay gas: "
                f"have {self.quote_balance}, gas {fill.gas_paid}"
            )
        self.quote_balance -= fill.gas_paid

        # Save trade record
        self.trade_history.append(
            {
                "timestamp": fill.timestamp,
                "side": fill.side,
                "token_in": fill.token_in,
                "token_out": fill.token_out,
                "amount_in": fill.amount_in,
                "amount_out": fill.amount_out,
                "execution_price": fill.execution_price,
                "fee_paid": fill.fee_paid,
                "gas_paid": fill.gas_paid,
                "slippage_pct": fill.slippage_pct,
                "base_balance": self.base_balance,
                "quote_balance": self.quote_balance,
            }
        )

    def get_equity(self, reference_price: float) -> float:
        """
        Calculate total portfolio equity in quote token.

        reference_price: price of 1 base_token in quote_token
        """
        if reference_price <= 0:
            raise ValueError("reference_price must be positive.")

        return self.quote_balance + self.base_balance * reference_price

    def get_balances(self) -> Dict[str, float]:
        return {
            self.base_token: self.base_balance,
            self.quote_token: self.quote_balance,
        }

    def summary(self, reference_price: float) -> Dict[str, float]:
        return {
            "base_balance": self.base_balance,
            "quote_balance": self.quote_balance,
            "equity_in_quote": self.get_equity(reference_price),
        }

    def __repr__(self) -> str:
        return (
            f"Portfolio(base_token={self.base_token}, "
            f"quote_token={self.quote_token}, "
            f"base_balance={self.base_balance:.6f}, "
            f"quote_balance={self.quote_balance:.6f})"
        )