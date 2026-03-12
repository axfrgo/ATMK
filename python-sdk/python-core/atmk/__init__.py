"""
ATMK — Agent Telemetry & Memory Kit
====================================
Production-grade SDK for instrumenting AI agents with
observability, memory, and evaluation capabilities.

Usage:
    from atmk import ATMKClient

    client = ATMKClient(api_key="atmk_sk_...")
    client.record_task(task_id="...", outcome="success", ...)

Auto-instrumentation:
    from atmk import patch_openai, trace

    patch_openai()  # Auto-capture all OpenAI calls

    @trace("my_function")
    def my_function():
        ...
"""

from atmk.client import ATMKClient, StrategyHub
from atmk.decorators import trace
from atmk.openai_hook import patch_openai
from atmk.types import TraceStepInput, TelemetryFrame

__version__ = "1.0.0"
__all__ = ["ATMKClient", "StrategyHub", "trace", "patch_openai", "TraceStepInput", "TelemetryFrame"]
