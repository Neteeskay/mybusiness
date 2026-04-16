from dataclasses import dataclass
from uuid import uuid4


@dataclass
class PaymentIntent:
    payment_id: str
    confirmation_url: str


class MockPaymentProvider:
    def create_payment(self, amount: float, currency: str) -> PaymentIntent:
        payment_id = str(uuid4())
        return PaymentIntent(payment_id=payment_id, confirmation_url=f"/mock-payments/{payment_id}")

    def confirm_payment(self, payment_id: str) -> bool:
        return True
