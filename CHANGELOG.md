# Changelog

All notable changes to mcp-router-gateway are documented in this file.

## [1.0.0] - 2027-01-01

### Added
- Multi-model LLM routing core (outer/engine.py) with lowest_cost and lowest_latency strategies.
- Per-provider circuit breakers with failure thresholds and cooldown windows.
- Deterministic TTL response cache and per-route USD spend tracking.
- Runnable outer_cli.py, PEP 621 pyproject.toml packaging, Dockerfile, and static observability dashboard (dashboard/).