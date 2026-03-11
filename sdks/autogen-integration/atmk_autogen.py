"""
AutoGen Integration for ATMK
Use: proxy = AutoGenTelemetryViaProxy(...); pass to GroupChat
"""

from atmk import ATMKClient
from typing import Any, Dict, List, Optional
import time
import uuid


class AutoGenTelemetryViaProxy:
    """Message interceptor for AutoGen agent communication"""

    def __init__(
        self,
        atmk_gateway: str,
        cohort_id: str = "autogen-swarm",
        api_key: str = "default-key",
    ):
        self.atmk_client = ATMKClient(
            gateway_url=atmk_gateway,
            agent_id=f"autogen-{uuid.uuid4().hex[:8]}",
            api_key=api_key,
        )
        self.cohort_id = cohort_id
        self.conversation_id = str(uuid.uuid4())
        self.message_count = 0
        self.start_time = time.time()

    def intercept_message(
        self,
        sender: str,
        recipient: str,
        message: str,
    ) -> None:
        """Intercept and log agent-to-agent messages"""
        self.message_count += 1

    def on_conversation_end(self, outcome: str) -> None:
        """Called when conversation/task completes"""
        elapsed = time.time() - self.start_time

        self.atmk_client.record_task(
            task_id=self.conversation_id,
            cohort_id=self.cohort_id,
            outcome="Success" if "success" in outcome.lower() else "Failure",
            final_answer=outcome,
            wall_clock_secs=elapsed,
            token_usage={
                "prompt_tokens": self.message_count * 100,  # Stub
                "completion_tokens": self.message_count * 50,
            },
        )
