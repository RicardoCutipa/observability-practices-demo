from .checkout.domain import CheckoutRequest
from .checkout.observability import Observability
from .checkout.service import CheckoutService


def main() -> None:
    observability = Observability.create()
    service = CheckoutService(observability)

    requests = [
        CheckoutRequest(
            order_id="ORD-5001",
            user_id="USR-10",
            amount=149.90,
            items=3,
            payment_method="card",
        ),
        CheckoutRequest(
            order_id="ORD-5002",
            user_id="USR-11",
            amount=0,
            items=1,
            payment_method="wallet",
        ),
    ]

    for request in requests:
        try:
            result = service.process(request)
            print(f"processed {result['status']} for {request.order_id} trace={result['trace_id']}")
        except ValueError as error:
            print(f"failed checkout for {request.order_id}: {error}")

    print("\nmetrics snapshot\n")
    print(observability.snapshot())


if __name__ == "__main__":
    main()
