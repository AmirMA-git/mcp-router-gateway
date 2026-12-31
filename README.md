# mcp-router-gateway

<p align="left">
  <a href="https://github.com/AmirMA-git/mcp-router-gateway/actions"><img src="https://img.shields.io/github/actions/workflow/status/AmirMA-git/mcp-router-gateway/ci.yml?style=flat-square&label=CI" alt="CI" /></a>
  <img src="https://img.shields.io/badge/Python-3.9%2B-161314?style=flat-square&logo=python&logoColor=E0A3AB" alt="Python" />
  <img src="https://img.shields.io/badge/Category-AI_%26_LLM_Infrastructure-4E8CC9?style=flat-square" alt="AI Infrastructure" />
  <img src="https://img.shields.io/badge/Routing-Cost_%7C_Latency_%7C_Failover-2FA37C?style=flat-square" alt="Routing" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-B66D77?style=flat-square" alt="MIT License" /></a>
</p>

Multi-model LLM router with cost/latency selection, per-provider circuit breakers, TTL response caching, token cost tracking, and a static observability dashboard.

---

## Background

Hardcoding a single LLM provider makes production AI features vulnerable to rate limits, regional timeouts, and runaway token bills. `mcp-router-gateway` implements a stdlib-only routing core (`router/engine.py`) that selects across local (`Ollama`, `vLLM`) and hosted (`Gemini`, `OpenAI`, `Anthropic`) models by `lowest_cost` or `lowest_latency`, trips circuit breakers on consecutive failures, serves repeated prompts from a TTL cache at zero cost, and tracks cumulative spend per route.

## Observability Dashboard & CLI Preview

<p align="center">
  <img src="docs/dashboard-preview.png" alt="MCP Router Gateway Observability Dashboard" width="100%" />
</p>

<p align="center">
  <img src="docs/cli-preview.svg" alt="MCP Router Gateway CLI Output" width="100%" />
</p>

---

## Quick Start

```bash
git clone https://github.com/AmirMA-git/mcp-router-gateway.git
cd mcp-router-gateway

# Run routing, circuit-breaker failover, and cache demo CLI
python3 router_cli.py --strategy lowest_cost

# Run unit tests
python3 -m unittest discover -s tests -v

# Serve the static observability dashboard
python3 -m http.server 8091 --directory dashboard
```

PEP 621 packaging (`pip install .` exposing `mcp-router`) and a Python 3.12 `Dockerfile` are included.

---

## License

MIT License. See [LICENSE](LICENSE). Maintained by [Amir M. Alimadadi](https://am-alimadadi.com).
