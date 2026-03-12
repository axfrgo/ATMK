"""
ATMK Type Definitions
=====================
Pydantic models for type-safe telemetry data.
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class TraceStepInput:
    """A single step in an agent's execution trace."""
    step_index: int
    step_type: str  # 'llm_call' | 'tool_call' | 'tool_result' | 'reasoning'
    content: Any
    tokens: int = 0
    duration_ms: int = 0

    def to_dict(self) -> dict:
        content = self.content
        if not isinstance(content, str):
            content = json.dumps(content)
        return {
            "step_index": self.step_index,
            "step_type": self.step_type,
            "content": content,
            "tokens": self.tokens,
            "duration_ms": self.duration_ms,
        }


@dataclass
class TokenUsage:
    """Token consumption for an LLM call."""
    prompt_tokens: int = 0
    completion_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    def to_dict(self) -> dict:
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
        }


@dataclass
class ToolInvocation:
    """Record of a tool being called during agent execution."""
    tool_name: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    result: Dict[str, Any] = field(default_factory=dict)
    latency_ms: float = 0.0

    def to_dict(self) -> dict:
        return {
            "tool_name": self.tool_name,
            "parameters": self.parameters,
            "result": self.result,
            "latency_ms": self.latency_ms,
        }


@dataclass
class TelemetryFrame:
    """Complete telemetry payload for a single agent task execution."""
    task_id: str
    agent_id: str
    cohort_id: str
    outcome: str  # 'success' | 'failure' | 'partial' | 'timeout'
    final_answer: str
    tools_invoked: List[ToolInvocation] = field(default_factory=list)
    reasoning_trace: str = ""
    trace_steps: List[TraceStepInput] = field(default_factory=list)
    token_usage: TokenUsage = field(default_factory=TokenUsage)
    api_costs_usd: float = 0.0
    wall_clock_secs: float = 0.0

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "agent_id": self.agent_id,
            "cohort_id": self.cohort_id,
            "outcome": self.outcome,
            "final_answer": self.final_answer,
            "tools_invoked": [t.to_dict() for t in self.tools_invoked],
            "reasoning_trace": self.reasoning_trace,
            "trace_steps": [s.to_dict() for s in self.trace_steps],
            "token_usage": self.token_usage.to_dict(),
            "api_costs_usd": self.api_costs_usd,
            "wall_clock_secs": self.wall_clock_secs,
        }
