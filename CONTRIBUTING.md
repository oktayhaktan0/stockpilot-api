# Contributing

Thank you for improving StockPilot API.

1. Open an issue for substantial changes so the API and migration strategy can be discussed.
2. Create a focused branch from `main`.
3. Preserve service-layer independence from infrastructure concerns.
4. Run `ruff check .`, `ruff format --check .`, `mypy app` and `pytest`.
5. Add tests for domain behavior, error semantics and concurrency-sensitive changes.
6. Document any breaking contract or configuration change in the pull request.

By contributing, you agree that your work will be licensed under the MIT License.
