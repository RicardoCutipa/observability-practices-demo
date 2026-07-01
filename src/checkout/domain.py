from dataclasses import dataclass


@dataclass(slots=True)
class CheckoutRequest:
    order_id: str
    user_id: str
    amount: float
    items: int
    payment_method: str

