"""
LangChain Integration for ATMK
Use: agent_executor.callbacks = [ATMKCallback(atmk_client)]
"""

from atmk import ATMKClient
from typing import Any, Dict, List, Optional


class ATMKCallback:
    """LangChain callback handler for ATMK telemetry"""

    def __init__(self, atmk_client: ATMKClient, cohort_id: str = "langchain-fleet"):
        self.atmk_client = atmk_client
        self.cohort_id = cohort_id
        self.current_task_id: Optional[str] = None
        self.tool_calls: List[Dict[str, Any]] = []
        self.reasoning_trace = ""
        self.start_time = 0.0

    def on_agent_start(self, **kwargs: Any) -> None:
        """Called when agent starts execution"""
        import time
        import uuid
        
        self.current_task_id = str(uuid.uuid4())
        self.start_time = time.time()
        self.tool_calls = []
        self.reasoning_trace = ""

    def on_tool_start(self, tool_name: str, **kwargs: Any) -> None:
        """Called before tool execution"""
        self.tool_calls.append({
            "tool_name": tool_name,
            "parameters": kwargs.get("inputs", {}),
            "result": {},
            "latency_ms": 0.0,
        })

    def on_tool_end(self, output: str, **kwargs: Any) -> None:
        """Called after tool execution"""
        if self.tool_calls:
            self.tool_calls[-1]["result"] = {"output": output}

    def on_agent_finish(self, finish: Dict[str, Any], **kwargs: Any) -> None:
        """Called when agent finishes"""
        import time
        
        if not self.current_task_id:
            return

        elapsed = time.time() - self.start_time
        outcome = "Success" if finish.get("return_values") else "Failure"
        final_answer = str(finish.get("return_values", ""))

        self.atmk_client.record_task(
            task_id=self.current_task_id,
            cohort_id=self.cohort_id,
            outcome=outcome,
            final_answer=final_answer,
            tools_invoked=self.tool_calls,
            reasoning_trace=self.reasoning_trace,
            wall_clock_secs=elapsed,
        )
