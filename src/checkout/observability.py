from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass

from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram, generate_latest


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
            "timestamp": self.formatTime(record, self.datefmt),
        }

        if hasattr(record, "event"):
            payload["event"] = record.event
        if hasattr(record, "trace_id"):
            payload["trace_id"] = record.trace_id
        if hasattr(record, "order_id"):
            payload["order_id"] = record.order_id
        if hasattr(record, "user_id"):
            payload["user_id"] = record.user_id
        if hasattr(record, "status"):
            payload["status"] = record.status
        if hasattr(record, "amount"):
            payload["amount"] = record.amount
        if hasattr(record, "duration_ms"):
            payload["duration_ms"] = record.duration_ms
        if hasattr(record, "error"):
            payload["error"] = record.error

        return json.dumps(payload)


def build_logger(name: str = "checkout") -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    logger.propagate = False
    return logger


@dataclass(slots=True)
class Observability:
    registry: CollectorRegistry
    checkout_requests_total: Counter
    checkout_request_duration_seconds: Histogram
    checkout_active_operations: Gauge
    checkout_revenue_total: Counter

    @classmethod
    def create(cls) -> "Observability":
        registry = CollectorRegistry()
        return cls(
            registry=registry,
            checkout_requests_total=Counter(
                "checkout_requests_total",
                "Number of checkout requests",
                ["status"],
                registry=registry,
            ),
            checkout_request_duration_seconds=Histogram(
                "checkout_request_duration_seconds",
                "Checkout request duration in seconds",
                registry=registry,
            ),
            checkout_active_operations=Gauge(
                "checkout_active_operations",
                "Currently active checkout operations",
                registry=registry,
            ),
            checkout_revenue_total=Counter(
                "checkout_revenue_total",
                "Total successful checkout revenue",
                registry=registry,
            ),
        )

    def record_success(self, amount: float, duration_seconds: float) -> None:
        self.checkout_requests_total.labels(status="success").inc()
        self.checkout_request_duration_seconds.observe(duration_seconds)
        self.checkout_revenue_total.inc(amount)

    def record_failure(self, duration_seconds: float) -> None:
        self.checkout_requests_total.labels(status="failure").inc()
        self.checkout_request_duration_seconds.observe(duration_seconds)

    def snapshot(self) -> str:
        return generate_latest(self.registry).decode("utf-8")


class DurationTimer:
    def __init__(self) -> None:
        self._started = time.perf_counter()

    def elapsed_seconds(self) -> float:
        return time.perf_counter() - self._started

