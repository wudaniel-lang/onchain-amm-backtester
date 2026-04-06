from dataclasses import dataclass


@dataclass
class FillResult:
    timestamp: str
    side: str
    token_in: str
    token_out: str
    amount_in: float
    amount_out: float
    execution_price: float
    fee_paid: float
    gas_paid: float
    slippage_pct: float