"""
ATMK Core SDK for Python
Minimal telemetry client for agent integration
"""

import requests
import json
import time
from typing import Any, Dict, List, Optional
from uuid import uuid4
from datetime import datetime


class ATMKClient:
    """Minimal ATMK telemetry client"""

    def __init__(
        self,
        gateway_url: str,
        agent_id: str,
        api_key: str,
        timeout_sec: float = 5.0,
    ):
        self.gateway_url = gateway_url
        self.agent_id = agent_id
        self.api_key = api_key
        self.timeout_sec = timeout_sec

    def record_task(
        self,
        task_id: str,
        cohort_id: str,
        outcome: str,  # "Success" | "Failure" | "Partial" | "Timeout"
        final_answer: str,
        tools_invoked: Optional[List[Dict[str, Any]]] = None,
        reasoning_trace: str = "",
        token_usage: Optional[Dict[str, int]] = None,
        api_costs_usd: float = 0.0,
        wall_clock_secs: float = 0.0,
    ) -> bool:
        """
        Record a completed task execution.
        Returns True if successfully sent to ledger.
        """
        frame = {
            "task_id": task_id,
            "agent_id": self.agent_id,
            "cohort_id": cohort_id,
            "outcome": outcome,
            "final_answer": final_answer,
            "tools_invoked": tools_invoked or [],
            "reasoning_trace": reasoning_trace,
            "planning_depth": len(reasoning_trace.split("\n")),
            "error_signal": None,
            "token_usage": {
                "prompt_tokens": token_usage.get("prompt_tokens", 0) if token_usage else 0,
                "completion_tokens": token_usage.get("completion_tokens", 0) if token_usage else 0,
            },
            "api_costs_usd": api_costs_usd,
            "wall_clock_secs": wall_clock_secs,
            "user_feedback": None,
            "is_exemplar": False,
            "timestamp_ns": int(time.time() * 1e9),
            "schema_version": "1.0.0",
            "agent_version": "1.0.0",
            "hardware_fingerprint": "python-sdk",
            "integrity_hash": "",  # Computed server-side
            "signature": None,
            "ledger_seq": None,
        }

        try:
            response = requests.post(
                f"{self.gateway_url}/telemetry/accept",
                json=frame,
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=self.timeout_sec,
            )
            return response.status_code == 200
        except requests.RequestException:
            return False

    def retrieve_strategies(
        self,
        task_description: str,
        k: int = 5,
        threshold: float = 0.75,
    ) -> List[Dict[str, Any]]:
        """
        Query memory for best strategies for a task.
        Returns list of [strategy, similarity_score] tuples.
        """
        try:
            response = requests.get(
                f"{self.gateway_url}/memory/query",
                params={
                    "goal": task_description,
                    "k": k,
                    "threshold": threshold,
                },
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=self.timeout_sec,
            )
            if response.status_code == 200:
                return response.json().get("strategies", [])
        except requests.RequestException:
            pass

        return []

    def health_check(self) -> bool:
        """Check if ATMK gateway is online"""
        try:
            response = requests.get(
                f"{self.gateway_url}/health",
                timeout=2.0,
            )
            return response.status_code == 200
        except requests.RequestException:
            return False
