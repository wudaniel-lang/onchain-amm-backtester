from dataclasses import dataclass
from enum import Enum


class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"


@dataclass
class Order:
    timestamp: str
    side: OrderSide
    token_in: str
    token_out: str
    amount_in: float