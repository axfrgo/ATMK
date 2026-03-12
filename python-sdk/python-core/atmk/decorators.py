"""
ATMK Decorators
===============
Auto-instrumentation decorators for agent functions.

Usage:
    from atmk import ATMKClient, trace

    client = ATMKClient()

    @trace("compute_answer", client=client)
    def compute_answer(question: str):
        return "42"
"""

import time
import functools
import logging
from typing import Optional, Callable
from atmk.types import TraceStepInput

logger = logging.getLogger("atmk")

# Global client reference for convenience
_global_client = None


def set_global_client(client):
    """Set the global ATMK client for decorator use."""
    global _global_client
    _global_client = client


def trace(
    name: str = None,
    step_type: str = "tool_call",
    client=None,
    capture_result: bool = True,
):
    """
    Decorator that auto-traces function execution.

    Records timing, input/output, and adds trace steps to the ATMK client's
    internal buffer. When record_task() is called, all buffered trace steps
    are included automatically.

    Args:
        name: Human-readable name for this step (defaults to function name)
        step_type: One of 'llm_call', 'tool_call', 'tool_result', 'reasoning'
        client: ATMKClient instance (uses global client if not provided)
        capture_result: Whether to capture the return value in the trace

    Example:
        @trace("search_web")
        def search(query: str):
            return requests.get(f"https://api.example.com/search?q={query}").json()
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            c = client or _global_client
            fn_name = name or func.__name__

            start = time.time()
            try:
                result = func(*args, **kwargs)
                duration_ms = int((time.time() - start) * 1000)

                if c:
                    # Record the call
                    c.add_trace_step(
                        step_type=step_type,
                        content=f"{fn_name}({_summarize_args(args, kwargs)})",
                        duration_ms=0,
                    )
                    # Record the result
                    if capture_result:
                        result_str = str(result)[:500]
                        c.add_trace_step(
                            step_type="tool_result",
                            content=result_str,
                            duration_ms=duration_ms,
                        )

                return result

            except Exception as e:
                duration_ms = int((time.time() - start) * 1000)
                if c:
                    c.add_trace_step(
                        step_type=step_type,
                        content=f"{fn_name}({_summarize_args(args, kwargs)})",
                        duration_ms=0,
                    )
                    c.add_trace_step(
                        step_type="tool_result",
                        content=f"ERROR: {str(e)[:300]}",
                        duration_ms=duration_ms,
                    )
                raise

        return wrapper
    return decorator


def _summarize_args(args, kwargs, max_len=200) -> str:
    """Create a human-readable summary of function arguments."""
    parts = []
    for a in args:
        s = repr(a)
        if len(s) > 50:
            s = s[:47] + "..."
        parts.append(s)
    for k, v in kwargs.items():
        s = repr(v)
        if len(s) > 50:
            s = s[:47] + "..."
        parts.append(f"{k}={s}")
    result = ", ".join(parts)
    if len(result) > max_len:
        result = result[:max_len - 3] + "..."
    return result
