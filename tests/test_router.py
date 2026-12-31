import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.engine import ModelRoute, ModelRouter  # noqa: E402


class TestModelRouter(unittest.TestCase):
    def test_failover_circuit_breaker_and_cache(self) -> None:
        routes = [
            ModelRoute("local-llama3.1", "ollama", 0.0, 0.0, max_latency_ms=900, failure_threshold=1),
            ModelRoute("gemini-2.5-flash", "google", 0.00015, 0.0006, max_latency_ms=650, failure_threshold=2),
        ]
        router = ModelRouter(routes, cache_ttl_s=60.0)

        def flaky_exec(route: ModelRoute, prompt: str) -> str:
            if route.name == "local-llama3.1":
                raise ConnectionError("Ollama daemon unavailable")
            return f"Handled by {route.name}: {prompt}"

        r1 = router.dispatch("Summarize Q1 architecture metrics", flaky_exec, strategy="lowest_cost")
        self.assertEqual(r1.model, "gemini-2.5-flash")
        self.assertFalse(r1.cached)
        self.assertEqual(router.metrics.failovers, 1)
        self.assertFalse(routes[0].is_available())

        r2 = router.dispatch("Summarize Q1 architecture metrics", flaky_exec, strategy="lowest_cost")
        self.assertTrue(r2.cached)
        self.assertEqual(r2.cost_usd, 0.0)
        self.assertEqual(router.metrics.cache_hits, 1)


if __name__ == "__main__":
    unittest.main()
