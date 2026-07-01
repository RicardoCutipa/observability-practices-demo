from __future__ import annotations

from uuid import uuid4

from .domain import CheckoutRequest
from .observability import DurationTimer, Observability, build_logger


class CheckoutService:
    def __init__(self, observability: Observability) -> None:
        self._observability = observability
        self._logger = build_logger()

    def process(self, request: CheckoutRequest) -> dict[str, str | float]:
        trace_id = str(uuid4())
        timer = DurationTimer()
        self._observability.checkout_active_operations.inc()

        self._logger.info(
            "checkout started",
            extra={
                "event": "checkout_started",
                "trace_id": trace_id,
                "order_id": request.order_id,
                "user_id": request.user_id,
                "amount": request.amount,
            },
        )

        try:
            self._validate(request)
            duration_seconds = timer.elapsed_seconds()
            duration_ms = round(duration_seconds * 1000, 2)
            self._observability.record_success(request.amount, duration_seconds)
            self._logger.info(
                "checkout completed",
                extra={
                    "event": "checkout_completed",
                    "trace_id": trace_id,
                    "order_id": request.order_id,
                    "user_id": request.user_id,
                    "status": "success",
                    "amount": request.amount,
                    "duration_ms": duration_ms,
                },
            )
            return {
                "trace_id": trace_id,
                "status": "success",
                "amount": request.amount,
            }
        except ValueError as error:
            duration_seconds = timer.elapsed_seconds()
            duration_ms = round(duration_seconds * 1000, 2)
            self._observability.record_failure(duration_seconds)
            self._logger.error(
                "checkout failed",
                extra={
                    "event": "checkout_failed",
                    "trace_id": trace_id,
                    "order_id": request.order_id,
                    "user_id": request.user_id,
                    "status": "failure",
                    "amount": request.amount,
                    "duration_ms": duration_ms,
                    "error": str(error),
                },
            )
            raise
        finally:
            self._observability.checkout_active_operations.dec()

    def _validate(self, request: CheckoutRequest) -> None:
        if request.amount <= 0:
            raise ValueError("amount must be positive")
        if request.items <= 0:
            raise ValueError("at least one item is required")
        if request.payment_method not in {"card", "wallet", "bank_transfer"}:
            raise ValueError("unsupported payment method")

