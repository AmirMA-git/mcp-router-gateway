#!/usr/bin/env python3
"""Runnable CLI for mcp-router-gateway demonstrating routing, failover, caching & cost ledger."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from router.engine import ModelRoute, ModelRouter


def run_demo(strategy: str, json_out: Path | None) -> int:
    routes = [
        ModelRoute("vllm-node-02", "self-hosted", 0.0, 0.0, max_latency_ms=320, failure_threshold=1),
        ModelRoute("llama3.1:8b", "ollama", 0.0, 0.0, max_latency_ms=420, failure_threshold=2),
        ModelRoute("gemini-2.5-flash", "google", 0.00015, 0.00060, max_latency_ms=390, failure_threshold=2),
        ModelRoute("claude-sonnet-4", "anthropic", 0.00300, 0.01500, max_latency_ms=640, failure_threshold=2),
    ]
    router = ModelRouter(routes, cache_ttl_s=120.0)

    def simulated_exec(route: ModelRoute, prompt: str) -> str:
        if route.name == "vllm-node-02":
            raise TimeoutError("upstream GPU worker timeout")
        return f"[{route.name}] Routed response for: {prompt[:48]}"

    prompts = [
        "Summarize substation Modbus TCP anomaly telemetry for executive review",
        "Summarize substation Modbus TCP anomaly telemetry for executive review",
        "Generate CIS hardening remediation checklist for Debian 12 edge nodes",
        "Compare Q1 corporate B2B fulfillment latency across regional warehouses",
    ]

    print("========================================================================")
    print(f" MCP-ROUTER-GATEWAY // STRATEGY: {strategy.upper()}")
    print("========================================================================")
    records = []
    for idx, p in enumerate(prompts, start=1):
        resp = router.dispatch(p, simulated_exec, strategy=strategy)
        tag = "CACHE" if resp.cached else "LIVE "
        print(
            f" [{tag}] req=#{idx} model={resp.model:<18} provider={resp.provider:<10} "
            f"latency={resp.latency_ms:>5.2f}ms cost=${resp.cost_usd:.6f}"
        )
        records.append(resp.__dict__)

    m = router.metrics
    print("------------------------------------------------------------------------")
    print(
        f" SUMMARY: total={m.total_requests} | cache_hits={m.cache_hits} | "
        f"failovers={m.failovers} | total_spend=${m.total_cost_usd:.6f}"
    )

    if json_out:
        json_out.parent.mkdir(parents=True, exist_ok=True)
        json_out.write_text(json.dumps({"metrics": m.__dict__, "requests": records}, indent=2), encoding="utf-8")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-model LLM routing, failover & cost ledger CLI.")
    parser.add_argument("--strategy", choices=("lowest_cost", "lowest_latency"), default="lowest_cost")
    parser.add_argument("--json-out", type=Path, help="Optional telemetry JSON export")
    args = parser.parse_args()
    return run_demo(args.strategy, args.json_out)


if __name__ == "__main__":
    sys.exit(main())
