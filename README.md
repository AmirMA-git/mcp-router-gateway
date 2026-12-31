# mcp-router-gateway

<p align="left">
  <a href="https://github.com/AmirMA-git/mcp-router-gateway/actions"><img src="https://img.shields.io/github/actions/workflow/status/AmirMA-git/mcp-router-gateway/ci.yml?style=flat-square&label=CI" alt="CI" /></a>
  <img src="https://img.shields.io/badge/Python-3.9%2B-161314?style=flat-square&logo=python&logoColor=E0A3AB" alt="Python" />
  <img src="https://img.shields.io/badge/Category-AI_%26_LLM_Infrastructure-4E8CC9?style=flat-square" alt="AI Infrastructure" />
  <img src="https://img.shields.io/badge/Routing-Cost_%7C_Latency_%7C_Failover-2FA37C?style=flat-square" alt="Routing" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-B66D77?style=flat-square" alt="MIT License" /></a>
</p>

**Multi-model LLM & tool-call router featuring cost/latency selection, provider circuit breakers, TTL response caching, token cost accounting, and a modern observability dashboard.**

---

## Observability Dashboard & CLI Preview

<p align="center">
  <img src="docs/dashboard-preview.png" alt="MCP Router Gateway Observability Dashboard" width="100%" />
</p>

<p align="center">
  <img src="docs/cli-preview.svg" alt="MCP Router Gateway CLI Output" width="100%" />
</p>

## Engineering Capabilities

- **Cost & Latency Routing Strategies**: Dynamically selects across local (`Ollama` / `vLLM`) and hosted (`Google Gemini`, `OpenAI`, `Anthropic`) models via `lowest_cost`, `lowest_latency`, or ordered failover chains.
- **Provider Circuit Breakers**: Automatically trips degraded upstreams after configurable consecutive failures and routes traffic to healthy fallbacks during cooldown windows.
- **Deterministic TTL Cache**: Deduplicates repeated prompts with zero-cost sub-millisecond cache hits.
- **Token & USD Cost Ledger**: Tracks prompt/completion token counts, failover rates, cache hit ratios, and cumulative spend per model.

## Quick Start

```bash
git clone https://github.com/AmirMA-git/mcp-router-gateway.git
cd mcp-router-gateway

# Run unit tests (failover, circuit breaker, TTL cache, cost accounting)
python3 -m unittest discover -s tests -v

# Preview the Observability Dashboard
python3 -m http.server 8091 --directory dashboard
```

## License

Released under the [MIT License](LICENSE). Maintained by [Amir M. Alimadadi](https://am-alimadadi.com).
