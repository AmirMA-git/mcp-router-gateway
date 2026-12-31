# Contributing to mcp-router-gateway

1. Keep the routing core (`router/engine.py`) free of heavy runtime dependencies so it embeds cleanly in edge services and CI environments.
2. Add deterministic unit tests under `tests/` for every new routing strategy, circuit-breaker state transition, or cost-accounting rule.
3. Run `python3 -m unittest discover -s tests -v` before opening a Pull Request.
