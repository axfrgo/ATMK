"""
CrewAI Integration for ATMK
Use: crew.telemetry_handler = CrewAIIntegration(...)
"""

from atmk import ATMKClient
from typing import Any, Dict, Optional
import time
import uuid


class CrewAIIntegration:
    """Telemetry proxy for CrewAI"""

    def __init__(
        self,
        gateway_url: str,
        cohort_id: str = "crew-fleet",
        api_key: str = "default-key",
    ):
        self.atmk_client = ATMKClient(
            gateway_url=gateway_url,
            agent_id=f"crew-{uuid.uuid4().hex[:8]}",
            api_key=api_key,
        )
        self.cohort_id = cohort_id
        self.task_stack = []

    def on_task_start(self, task_name: str, agent_name: str) -> None:
        """Called when CrewAI task starts"""
        task_id = str(uuid.uuid4())
        self.task_stack.append({
            "task_id": task_id,
            "task_name": task_name,
            "agent_name": agent_name,
            "start_time": time.time(),
            "tools_used": [],
        })

    def on_task_end(self, result: str) -> None:
        """Called when CrewAI task completes"""
        if not self.task_stack:
            return

        task_ctx = self.task_stack.pop()
        elapsed = time.time() - task_ctx["start_time"]

        self.atmk_client.record_task(
            task_id=task_ctx["task_id"],
            cohort_id=self.cohort_id,
            outcome="Success" if result else "Failure",
            final_answer=result,
            wall_clock_secs=elapsed,
        )

    def on_tool_usage(self, tool_name: str, tool_input: str) -> None:
        """Called when a tool is invoked"""
        if self.task_stack:
            self.task_stack[-1]["tools_used"].append(tool_name)
