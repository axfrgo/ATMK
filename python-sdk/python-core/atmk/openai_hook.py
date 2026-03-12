"""
ATMK OpenAI Hook
================
Monkey-patch the OpenAI Python client to auto-capture
every LLM call as a trace step.

Usage:
    from atmk import ATMKClient, patch_openai

    client = ATMKClient()
    patch_openai(client)

    # Now every OpenAI call is automatically traced:
    from openai import OpenAI
    oai = OpenAI()
    oai.chat.completions.create(...)  # ← auto-traced!
"""

import time
import json
import logging
from typing import Optional

logger = logging.getLogger("atmk")

_original_create = None
_patched = False


def patch_openai(client=None):
    """
    Monkey-patch the OpenAI ChatCompletion.create method to auto-trace calls.

    Args:
        client: ATMKClient instance. If None, uses the global client from decorators.
    """
    global _original_create, _patched

    if _patched:
        logger.warning("OpenAI already patched — skipping")
        return

    try:
        from openai import OpenAI
        from openai.resources.chat.completions import Completions
    except ImportError:
        logger.warning("openai package not installed — patch_openai() is a no-op")
        return

    if client is None:
        from atmk.decorators import _global_client
        client = _global_client

    _original_create = Completions.create

    def traced_create(self, *args, **kwargs):
        c = client
        if c is None:
            from atmk.decorators import _global_client
            c = _global_client

        start = time.time()

        # Extract model name for trace
        model = kwargs.get("model", "unknown")
        messages = kwargs.get("messages", [])
        last_msg = messages[-1].get("content", "")[:200] if messages else ""

        try:
            response = _original_create(self, *args, **kwargs)
            duration_ms = int((time.time() - start) * 1000)

            # Extract token usage
            tokens = 0
            if hasattr(response, "usage") and response.usage:
                tokens = response.usage.total_tokens

            # Extract response content
            content = ""
            if response.choices:
                msg = response.choices[0].message
                if msg.content:
                    content = msg.content[:300]
                elif msg.tool_calls:
                    tool_names = [tc.function.name for tc in msg.tool_calls]
                    content = f"Tool calls: {', '.join(tool_names)}"

            if c:
                c.add_trace_step(
                    step_type="llm_call",
                    content=f"[{model}] {last_msg[:100]}... → {content[:100]}",
                    tokens=tokens,
                    duration_ms=duration_ms,
                )

            return response

        except Exception as e:
            duration_ms = int((time.time() - start) * 1000)
            if c:
                c.add_trace_step(
                    step_type="llm_call",
                    content=f"[{model}] ERROR: {str(e)[:200]}",
                    tokens=0,
                    duration_ms=duration_ms,
                )
            raise

    Completions.create = traced_create
    _patched = True
    logger.info("OpenAI client patched — all LLM calls will be auto-traced")


def unpatch_openai():
    """Restore the original OpenAI create method."""
    global _original_create, _patched

    if not _patched or _original_create is None:
        return

    try:
        from openai.resources.chat.completions import Completions
        Completions.create = _original_create
        _patched = False
        logger.info("OpenAI client unpatched")
    except ImportError:
        pass
