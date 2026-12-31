"""Multi-model LLM routing engine with circuit breakers, TTL response cache, and USD cost accounting."""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import time
from typing import Callable, Dict, List, Optional, Tuple


@dataclass
class ModelRoute:
    name: str
    provider: str
    input_cost_per_1k: float
    output_cost_per_1k: float
    max_latency_ms: int = 4000
    failure_threshold: int = 3
    cooldown_seconds: float = 30.0
    consecutive_failures: int = 0
    open_until: float = 0.0

    def is_available(self, now: Optional[float] = None) -> bool:
        ts = now if now is not None else time.time()
        return ts >= self.open_until

    def record_success(self) -> None:
        self.consecutive_failures = 0
        self.open_until = 0.0

    def record_failure(self, now: Optional[float] = None) -> None:
        ts = now if now is not None else time.time()
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.failure_threshold:
            self.open_until = ts + self.cooldown_seconds


@dataclass
class RouteResponse:
    model: str
    provider: str
    output: str
    cached: bool
    latency_ms: float
    prompt_tokens: int
    completion_tokens: int
    cost_usd: float


@dataclass
class RouterMetrics:
    total_requests: int = 0
    cache_hits: int = 0
    failovers: int = 0
    total_cost_usd: float = 0.0
    per_model_calls: Dict[str, int] = field(default_factory=dict)


class ModelRouter:
    """Deterministic multi-provider router supporting cost/latency selection and failover."""

    def __init__(self, routes: List[ModelRoute], cache_ttl_s: float = 300.0) -> None:
        self.routes = routes
        self.cache_ttl_s = cache_ttl_s
        self._cache: Dict[str, Tuple[float, RouteResponse]] = {}
        self.metrics = RouterMetrics()

    @staticmethod
    def _cache_key(prompt: str, strategy: str) -> str:
        return hashlib.sha256(f"{strategy}::{prompt}".encode("utf-8")).hexdigest()

    @staticmethod
    def _estimate_tokens(text: str) -> int:
        return max(1, len(text.split()) * 4 // 3)

    def _ordered_routes(self, strategy: str) -> List[ModelRoute]:
        available = [r for r in self.routes if r.is_available()]
        if strategy == "lowest_cost":
            return sorted(available, key=lambda r: r.input_cost_per_1k + r.output_cost_per_1k)
        if strategy == "lowest_latency":
            return sorted(available, key=lambda r: r.max_latency_ms)
        return available

    def dispatch(
        self,
        prompt: str,
        executor: Callable[[ModelRoute, str], str],
        strategy: str = "lowest_cost",
        use_cache: bool = True,
    ) -> RouteResponse:
        self.metrics.total_requests += 1
        key = self._cache_key(prompt, strategy)
        now = time.time()

        if use_cache and key in self._cache:
            expires_at, cached_resp = self._cache[key]
            if now < expires_at:
                self.metrics.cache_hits += 1
                return RouteResponse(
                    model=cached_resp.model,
                    provider=cached_resp.provider,
                    output=cached_resp.output,
                    cached=True,
                    latency_ms=0.2,
                    prompt_tokens=cached_resp.prompt_tokens,
                    completion_tokens=cached_resp.completion_tokens,
                    cost_usd=0.0,
                )

        candidates = self._ordered_routes(strategy)
        if not candidates:
            raise RuntimeError("All model routes are currently circuit-broken.")

        last_err: Optional[Exception] = None
        for idx, route in enumerate(candidates):
            start = time.perf_counter()
            try:
                output = executor(route, prompt)
                elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
                route.record_success()
                if idx > 0:
                    self.metrics.failovers += 1

                p_tok = self._estimate_tokens(prompt)
                c_tok = self._estimate_tokens(output)
                cost = round(
                    (p_tok / 1000.0) * route.input_cost_per_1k + (c_tok / 1000.0) * route.output_cost_per_1k,
                    6,
                )
                self.metrics.total_cost_usd = round(self.metrics.total_cost_usd + cost, 6)
                self.metrics.per_model_calls[route.name] = self.metrics.per_model_calls.get(route.name, 0) + 1

                resp = RouteResponse(
                    model=route.name,
                    provider=route.provider,
                    output=output,
                    cached=False,
                    latency_ms=elapsed_ms,
                    prompt_tokens=p_tok,
                    completion_tokens=c_tok,
                    cost_usd=cost,
                )
                if use_cache:
                    self._cache[key] = (now + self.cache_ttl_s, resp)
                return resp
            except Exception as exc:  # noqa: BLE001
                route.record_failure()
                last_err = exc

        raise RuntimeError(f"All fallback routes failed. Last error: {last_err}")
