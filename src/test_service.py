from .checkout.domain import CheckoutRequest
from .checkout.observability import Observability
from .checkout.service import CheckoutService


def test_successful_checkout_records_metrics() -> None:
    observability = Observability.create()
    service = CheckoutService(observability)

    result = service.process(
        CheckoutRequest(
            order_id="ORD-5001",
            user_id="USR-10",
            amount=149.90,
            items=3,
            payment_method="card",
        )
    )

    metrics = observability.snapshot()

    assert result["status"] == "success"
    assert "checkout_requests_total{status=\"success\"} 1.0" in metrics
    assert "checkout_revenue_total" in metrics
    assert "checkout_active_operations 0.0" in metrics


def test_failed_checkout_records_failure_metric() -> None:
    observability = Observability.create()
    service = CheckoutService(observability)

    try:
        service.process(
            CheckoutRequest(
                order_id="ORD-5002",
                user_id="USR-11",
                amount=0,
                items=1,
                payment_method="wallet",
            )
        )
    except ValueError as error:
        assert "amount must be positive" in str(error)
    else:
        raise AssertionError("expected ValueError")

    metrics = observability.snapshot()
    assert "checkout_requests_total{status=\"failure\"} 1.0" in metrics
    assert "checkout_active_operations 0.0" in metrics
