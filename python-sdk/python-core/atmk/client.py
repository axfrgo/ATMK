"""
ATMK Client
===========
Production telemetry client with auth, retries, and trace capture.
"""

import os
import time
import logging
import requests
from typing import Any, Dict, List, Optional
from uuid import uuid4
from atmk.types import TelemetryFrame, TraceStepInput, TokenUsage, ToolInvocation

logger = logging.getLogger("atmk")


class ATMKClient:
    """
    ATMK telemetry client for agent instrumentation.

    Usage:
        client = ATMKClient(api_key="atmk_sk_...")
        client.record_task(
            task_id="task-001",
            cohort_id="prod-fleet",
            outcome="success",
            final_answer="42",
        )
    """

    def __init__(
        self,
        gateway_url: str = None,
        agent_id: str = None,
        api_key: str = None,
        timeout_sec: float = 5.0,
        max_retries: int = 2,
    ):
        self.gateway_url = (
            gateway_url
            or os.environ.get("ATMK_GATEWAY_URL", "http://localhost:8080")
        ).rstrip("/")
        self.agent_id = agent_id or f"agent-{uuid4().hex[:8]}"
        self.api_key = api_key or os.environ.get("ATMK_API_KEY", "atmk_sk_test")
        self.timeout_sec = timeout_sec
        self.max_retries = max_retries

        # Internal trace buffer for auto-instrumentation
        self._trace_buffer: List[TraceStepInput] = []
        self._step_counter = 0

        logger.info(
            "ATMK Client initialized — gateway=%s agent=%s",
            self.gateway_url,
            self.agent_id,
        )

    # ── Core API ──────────────────────────────────────────────────────────

    def record_task(
        self,
        task_id: str,
        outcome: str,
        final_answer: str = "",
        task_type: str = "general",
        cohort_id: str = "default",
        tools_invoked: Optional[List[Dict[str, Any]]] = None,
        reasoning_trace: str = "",
        trace_steps: Optional[List[Dict[str, Any]]] = None,
        token_usage: Optional[Dict[str, int]] = None,
        api_costs_usd: float = 0.0,
        wall_clock_secs: float = 0.0,
        strategy_id: Optional[int] = None,
    ) -> bool:
        """
        Record a completed task execution.
        Returns the run ID if successful, None otherwise.
        """
        task_id = task_id or str(uuid4())

        # Use buffered traces if none provided
        steps = trace_steps or [s.__dict__ for s in self._trace_buffer]

        frame = {
            "task_id": task_id,
            "task_type": task_type,
            "agent_id": self.agent_id,
            "cohort_id": cohort_id,
            "outcome": outcome,
            "final_answer": final_answer,
            "tools_invoked": tools_invoked or [],
            "reasoning_trace": reasoning_trace,
            "trace_steps": steps,
            "token_usage": token_usage or {"prompt_tokens": 0, "completion_tokens": 0},
            "api_costs_usd": api_costs_usd,
            "wall_clock_secs": wall_clock_secs,
            "strategy_id": strategy_id,
        }

        result = self._post("/api/telemetry/accept", frame)

        # Clear trace buffer after successful send
        if result:
            self._trace_buffer.clear()
            self._step_counter = 0
            run_id = result.get("id")
            logger.info("Task recorded — run_id=%s outcome=%s", run_id, outcome)
            return run_id

        return None

    def add_trace_step(
        self,
        step_type: str,
        content: Any,
        tokens: int = 0,
        duration_ms: int = 0,
    ):
        """Manually add a trace step to the internal buffer."""
        step = TraceStepInput(
            step_index=self._step_counter,
            step_type=step_type,
            content=content,
            tokens=tokens,
            duration_ms=duration_ms,
        )
        self._trace_buffer.append(step)
        self._step_counter += 1
        return step

    # ── Key Management ────────────────────────────────────────────────────

    def create_key(self, name: str) -> Optional[str]:
        """Create a new API key. Returns the full key string (save it!)."""
        result = self._post("/api/keys", {"name": name})
        if result:
            return result.get("key")
        return None

    def list_keys(self) -> List[Dict]:
        """List all active API keys (masked)."""
        result = self._get("/api/keys")
        if result:
            return result.get("data", [])
        return []

    def revoke_key(self, key_id: int) -> bool:
        """Revoke an API key by ID."""
        return self._delete(f"/api/keys/{key_id}")

    # ── Read APIs ─────────────────────────────────────────────────────────

    def get_stats(self) -> Optional[Dict]:
        """Get dashboard statistics."""
        return self._get("/api/stats")

    def get_runs(self, limit: int = 50) -> List[Dict]:
        """Get recent agent runs."""
        result = self._get(f"/api/runs?limit={limit}")
        if result:
            return result.get("runs", result.get("data", []))
        return []

    def get_run(self, run_id: int) -> Optional[Dict]:
        """Get detailed run info including trace."""
        return self._get(f"/api/runs/{run_id}")

    def get_strategies(self, limit: int = 50) -> List[Dict]:
        """Get known strategies."""
        result = self._get(f"/api/strategies?limit={limit}")
        if result:
            return result.get("strategies", result.get("data", []))
        return []

    def health_check(self) -> bool:
        """Check if ATMK gateway is reachable."""
        try:
            resp = requests.get(
                f"{self.gateway_url}/api/stats",
                timeout=2.0,
            )
            return resp.status_code == 200
        except requests.RequestException:
            return False

    # ── Internals ─────────────────────────────────────────────────────────

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": f"atmk-python/1.0.0",
        }

    def _post(self, path: str, data: dict) -> Optional[dict]:
        for attempt in range(self.max_retries + 1):
            try:
                resp = requests.post(
                    f"{self.gateway_url}{path}",
                    json=data,
                    headers=self._headers(),
                    timeout=self.timeout_sec,
                )
                if resp.status_code == 200:
                    return resp.json()
                elif resp.status_code == 401:
                    logger.error("ATMK auth failed — check API key")
                    return None
                else:
                    logger.warning(
                        "ATMK POST %s returned %s (attempt %d/%d)",
                        path, resp.status_code, attempt + 1, self.max_retries + 1,
                    )
            except requests.RequestException as e:
                logger.warning(
                    "ATMK POST %s failed: %s (attempt %d/%d)",
                    path, e, attempt + 1, self.max_retries + 1,
                )
            if attempt < self.max_retries:
                time.sleep(0.5 * (attempt + 1))
        return None

    def _get(self, path: str) -> Optional[dict]:
        try:
            resp = requests.get(
                f"{self.gateway_url}{path}",
                headers=self._headers(),
                timeout=self.timeout_sec,
            )
            if resp.status_code == 200:
                return resp.json()
        except requests.RequestException as e:
            logger.warning("ATMK GET %s failed: %s", path, e)
        return None

    def _delete(self, path: str) -> bool:
        try:
            resp = requests.delete(
                f"{self.gateway_url}{path}",
                headers=self._headers(),
                timeout=self.timeout_sec,
            )
            return resp.status_code == 200
        except requests.RequestException:
            return False


class StrategyHub:
    """
    ATMK Strategy Hub for collective agent intelligence.
    
    Allows agents to request high-performing strategies and contribute
    their own reasoning patterns to the global/namespace pool.
    """

    def __init__(self, client: ATMKClient):
        self.client = client

    def recommend(
        self,
        task_type: str,
        context: Optional[Dict[str, Any]] = None,
        tool_availability: Optional[List[str]] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Request a recommended strategy for a given task.
        
        Args:
            task_type: The type of task (e.g. 'market_research')
            context: Optional dictionary of environment context
            tool_availability: Optional list of tools the agent has access to
            
        Returns:
            A strategy dictionary with 'strategy_id', 'tool_chain', and 'rationale'
        """
        payload = {
            "task_type": task_type,
            "environment_context": context,
            "tool_availability": tool_availability,
        }
        result = self.client._post("/api/strategies/recommend", payload)
        if result and result.get("success"):
            return result.get("data")
        return None

    def record_outcome(self, strategy_id: int, success: bool, cost: float = 0.0):
        """
        Explicitly record the outcome of using a recommended strategy.
        Note: This is also automatically handled by record_task() if strategy_id is provided.
        """
        # For now, we reuse the telemetry acceptor for feedback
        # A dedicated /feedback endpoint could be added for specialized evolution tracking
        pass
