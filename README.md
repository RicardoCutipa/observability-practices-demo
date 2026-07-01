# Observability Practices Demo

This repository is a companion demo for an article about observability practices.

It uses `Python` and `Prometheus` to show three core ideas:

- structured logs for debugging
- metrics for system health and performance
- trace-friendly request IDs for following one operation across events
- Prometheus-compatible metric output that can be scraped by an observability platform

## Scenario

The example simulates a checkout service. Every checkout request:

- writes structured logs
- records success or failure metrics
- measures duration
- tracks active operations

That is the foundation of observability in a real service: being able to answer what happened, how often it happens, and how long it takes.

## Project layout

- `src/checkout/domain.py`: checkout request model
- `src/checkout/observability.py`: logger and Prometheus metrics
- `src/checkout/service.py`: checkout workflow
- `src/main.py`: runnable demo
- `src/test_service.py`: tests for success, failure, and metrics

## Run locally

```bash
python -m pip install -r requirements.txt
python -m pytest
python -m src.main
```

## What to look for

- JSON logs with a `trace_id`
- Prometheus counters for success and failure
- request duration metrics
- a gauge showing active operations

## Why this matters

Good observability is not only about collecting data. It is about designing a service so that failures, slowdowns, and unusual behavior become visible fast enough to act on them.
