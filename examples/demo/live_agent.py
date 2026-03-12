"""
ATMK Live Agent Demo — LangChain ReAct Agent with Real-Time Telemetry
=====================================================================
Runs a LangChain ReAct agent with multiple tools, streaming every task
execution to the ATMK Control Hub dashboard in real-time.

Usage:
    set OPENAI_API_KEY=sk-...
    python demo/live_agent.py

    # Or without an API key (uses simulated mode):
    python demo/live_agent.py --simulate
"""

import os
import sys
import time
import json
import math
import random
import hashlib
import argparse
import requests
from datetime import datetime
from uuid import uuid4
from typing import Any, Dict, List, Optional


# ─── ATMK Telemetry Client (inline, no pip install needed) ───────────────────

class ATMKTelemetryClient:
    """Lightweight client that sends telemetry frames to the ATMK Control Hub API."""

    def __init__(self, gateway_url: str = "http://localhost:8080", agent_id: str = None, api_key: str = "atmk_sk_test"):
        self.gateway_url = gateway_url.rstrip("/")
        self.agent_id = agent_id or f"langchain-{uuid4().hex[:8]}"
        self.api_key = api_key

    def send_frame(
        self,
        task_id: str,
        cohort_id: str,
        outcome: str,
        final_answer: str,
        tools_invoked: list = None,
        reasoning_trace: str = "",
        token_usage: dict = None,
        trace_steps: list = None,
        api_costs_usd: float = 0.0,
        wall_clock_secs: float = 0.0,
    ) -> bool:
        frame = {
            "task_id": task_id,
            "agent_id": self.agent_id,
            "cohort_id": cohort_id,
            "outcome": outcome,
            "final_answer": final_answer,
            "tools_invoked": tools_invoked or [],
            "reasoning_trace": reasoning_trace,
            "token_usage": token_usage or {"prompt_tokens": 0, "completion_tokens": 0},
            "api_costs_usd": api_costs_usd,
            "wall_clock_secs": wall_clock_secs,
            "trace_steps": trace_steps or [],
        }
        try:
            resp = requests.post(
                f"{self.gateway_url}/api/telemetry/accept",
                json=frame,
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=5,
            )
            if resp.status_code == 200:
                data = resp.json()
                print(f"  ✅ ATMK: Frame accepted (run #{data.get('id', '?')})")
                return True
            else:
                print(f"  ❌ ATMK: Server returned {resp.status_code}")
                return False
        except requests.RequestException as e:
            print(f"  ❌ ATMK: Connection error — {e}")
            return False


# ─── Pure OpenAI Agent with Tools ────────────────────────────────────────────

def run_openai_agent(tasks: List[str], atmk: ATMKTelemetryClient, cohort_id: str):
    """Run a pure OpenAI function-calling agent on multiple tasks with ATMK telemetry."""
    try:
        from openai import OpenAI
    except ImportError:
        print("\n❌ Error: The 'openai' package is not installed.")
        print("   Please run: pip install openai\n")
        return

    client = OpenAI() # Uses OPENAI_API_KEY env var

    # ── Define tools ──
    def calculator(expression: str) -> str:
        """Evaluate a mathematical expression."""
        try:
            allowed = {
                "abs": abs, "round": round, "min": min, "max": max,
                "pow": pow, "sqrt": math.sqrt, "pi": math.pi, "e": math.e,
                "log": math.log, "sin": math.sin, "cos": math.cos,
            }
            result = eval(expression, {"__builtins__": {}}, allowed)
            return str(result)
        except Exception as e:
            return f"Error: {e}"

    def web_search(query: str) -> str:
        """Search the web for information (simulated with knowledge)."""
        knowledge = {
            "python": "Python is a high-level programming language created by Guido van Rossum in 1991. It emphasizes code readability and supports multiple paradigms.",
            "langchain": "LangChain is a framework for developing applications powered by language models. It provides tools for chains, agents, and retrieval.",
            "atmk": "ATMK is an Agent Experience Infrastructure for real-time memory and learning.",
            "machine learning": "Machine learning is a subset of AI that enables systems to learn from data. Key types: supervised, unsupervised, and reinforcement learning.",
            "climate": "Global average temperature has risen ~1.1°C since pre-industrial times. The Paris Agreement aims to limit warming to 1.5°C.",
            "space": "The observable universe is ~93 billion light-years in diameter. It contains ~2 trillion galaxies and ~10^24 stars.",
            "quantum": "Quantum computing uses qubits that can exist in superposition. Key algorithms: Shor's (factoring), Grover's (search).",
            "blockchain": "Blockchain is a distributed ledger technology. Bitcoin was the first application (2009). Smart contracts run on Ethereum.",
            "neural": "Neural networks are computing systems inspired by biological networks. Deep learning uses multiple layers for feature extraction.",
        }
        query_lower = query.lower()
        for key, info in knowledge.items():
            if key in query_lower:
                return info
        return f"Search results for '{query}': Broad topic. Includes recent developments and practical applications."

    def text_analyzer(text: str) -> str:
        words = text.split()
        sentences = text.count(".") + text.count("!") + text.count("?")
        avg_word_len = sum(len(w) for w in words) / max(len(words), 1)
        unique_words = len(set(w.lower() for w in words))
        return json.dumps({
            "word_count": len(words),
            "sentence_count": max(sentences, 1),
            "unique_words": unique_words,
            "avg_word_length": round(avg_word_len, 1),
        })

    def hash_generator(data: str) -> str:
         return hashlib.sha256(data.encode()).hexdigest()

    available_functions = {
        "calculator": calculator,
        "web_search": web_search,
        "text_analyzer": text_analyzer,
        "hash_generator": hash_generator,
    }

    tools = [
        {
            "type": "function",
            "function": {
                "name": "calculator",
                "description": "Evaluate a mathematical expression. Input: a math expression like '2 + 2' or 'sqrt(144)'",
                "parameters": {
                    "type": "object",
                    "properties": {"expression": {"type": "string"}},
                    "required": ["expression"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "web_search",
                "description": "Search the web for information on any topic.",
                "parameters": {
                    "type": "object",
                    "properties": {"query": {"type": "string"}},
                    "required": ["query"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "text_analyzer",
                "description": "Analyze text for statistics like word count.",
                "parameters": {
                    "type": "object",
                    "properties": {"text": {"type": "string"}},
                    "required": ["text"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "hash_generator",
                "description": "Generate a SHA-256 hash of input data.",
                "parameters": {
                    "type": "object",
                    "properties": {"data": {"type": "string"}},
                    "required": ["data"]
                }
            }
        }
    ]

    print(f"\n{'='*60}")
    print(f"  ATMK Live Agent — OpenAI Native")
    print(f"  Agent ID: {atmk.agent_id}")
    print(f"  Cohort:   {cohort_id}")
    print(f"  Tasks:    {len(tasks)}")
    print(f"{'='*60}\n")

    for i, task in enumerate(tasks, 1):
        task_id = str(uuid4())
        print(f"\n{'─'*50}")
        print(f"  Task {i}/{len(tasks)}: {task}")
        print(f"{'─'*50}")

        start = time.time()
        tools_used = []
        reasoning = ""
        outcome = "success"
        answer = ""
        total_prompt_tokens = 0
        total_completion_tokens = 0

        messages = [
            {"role": "system", "content": "You are a helpful assistant. Use tools to find answers and perform operations."},
            {"role": "user", "content": task}
        ]

        try:
            # Agent Loop
            step_idx = 0
            trace_steps = []
            for step in range(5):
                iter_start = time.time()
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages,
                    tools=tools,
                    temperature=0.3
                )
                iter_latency = (time.time() - iter_start) * 1000
                
                msg = response.choices[0].message
                
                # Accumulate tokens
                tokens = 0
                if response.usage:
                    total_prompt_tokens += response.usage.prompt_tokens
                    total_completion_tokens += response.usage.completion_tokens
                    tokens = response.usage.total_tokens

                # Track LLM Step
                trace_steps.append({
                    "step_index": step_idx,
                    "step_type": "llm_call",
                    "content": msg.content or "(empty thought)",
                    "tokens": tokens,
                    "duration_ms": int(iter_latency)
                })
                step_idx += 1

                if msg.tool_calls:
                    messages.append(msg)
                    for tool_call in msg.tool_calls:
                        function_name = tool_call.function.name
                        function_to_call = available_functions[function_name]
                        function_args = json.loads(tool_call.function.arguments)
                        
                        tool_start = time.time()
                        try:
                            function_response = function_to_call(**function_args)
                        except Exception as e:
                            function_response = f"Error: {e}"
                        tool_latency = (time.time() - tool_start) * 1000

                        tools_used.append({
                            "tool_name": function_name,
                            "parameters": function_args,
                            "result": {"output": str(function_response)[:200]},
                            "latency_ms": tool_latency,
                        })

                        # Track Tool Steps
                        trace_steps.append({
                            "step_index": step_idx,
                            "step_type": "tool_call",
                            "content": f"{function_name}({function_args})",
                            "tokens": 0,
                            "duration_ms": 0
                        })
                        step_idx += 1
                        
                        trace_steps.append({
                            "step_index": step_idx,
                            "step_type": "tool_result",
                            "content": function_response,
                            "tokens": 0,
                            "duration_ms": int(tool_latency)
                        })
                        step_idx += 1
                        
                        reasoning += f"Thought: I need to call {function_name} with {function_args}\n"
                        reasoning += f"Observation: {function_response}\n\n"

                        messages.append({
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": function_name,
                            "content": function_response,
                        })
                else:
                    answer = msg.content
                    break
                    
            if not answer:
                answer = "Max iterations reached without a final answer."
                outcome = "failure"

        except Exception as e:
            outcome = "failure"
            answer = f"Error: {str(e)}"
            print(f"  ⚠️  Agent error: {e}")

        elapsed = time.time() - start
        cost = (total_prompt_tokens * 0.00000015) + (total_completion_tokens * 0.0000006)

        print(f"\n  📊 Result: {answer[:100]}{'...' if len(answer) > 100 else ''}")
        print(f"  ⏱️  Duration: {elapsed:.1f}s | Tools: {len(tools_used)} | Cost: ${cost:.4f}")

        # Send telemetry to ATMK
        atmk.send_frame(
            task_id=task_id,
            cohort_id=cohort_id,
            outcome=outcome,
            final_answer=answer,
            tools_invoked=tools_used,
            reasoning_trace=reasoning,
            trace_steps=trace_steps,
            token_usage={"prompt_tokens": total_prompt_tokens, "completion_tokens": total_completion_tokens},
            api_costs_usd=cost,
            wall_clock_secs=elapsed,
        )

        time.sleep(1)

    print(f"\n{'='*60}")
    print(f"  ✅ All {len(tasks)} tasks complete!")
    print(f"  📡 View live results: http://localhost:3000")
    print(f"{'='*60}\n")


# ─── Simulated Mode (no API key needed) ──────────────────────────────────────

def run_simulated_agent(tasks: List[str], atmk: ATMKTelemetryClient, cohort_id: str):
    """Simulate agent runs with realistic data — no OpenAI key needed."""

    simulated_results = [
        {"answer": "Python was created by Guido van Rossum in 1991. It emphasizes readability and supports multiple paradigms.", "tools": ["WebSearch", "TextAnalyzer"], "outcome": "success"},
        {"answer": "sqrt(144) = 12, and 12^3 = 1728", "tools": ["Calculator"], "outcome": "success"},
        {"answer": "LangChain is a framework for LLM apps. Key features: chains, agents, retrieval-augmented generation.", "tools": ["WebSearch"], "outcome": "success"},
        {"answer": "The SHA-256 hash of 'ATMK' is a 64-character hex string representing a unique fingerprint.", "tools": ["HashGenerator", "TextAnalyzer"], "outcome": "success"},
        {"answer": "Climate change has raised temps ~1.1°C. Paris Agreement targets 1.5°C limit.", "tools": ["WebSearch", "Calculator"], "outcome": "success"},
        {"answer": "Error: Rate limit exceeded during multi-step reasoning", "tools": ["WebSearch"], "outcome": "failure"},
        {"answer": "Quantum computing uses qubits in superposition. Shor's algorithm factors large numbers exponentially faster.", "tools": ["WebSearch", "TextAnalyzer"], "outcome": "success"},
        {"answer": "Neural networks: input layer → hidden layers → output. Backpropagation adjusts weights.", "tools": ["WebSearch", "Calculator", "TextAnalyzer"], "outcome": "success"},
    ]

    print(f"\n{'='*60}")
    print(f"  ATMK Live Agent — SIMULATED MODE")
    print(f"  Agent ID: {atmk.agent_id}")
    print(f"  Cohort:   {cohort_id}")
    print(f"  Tasks:    {len(tasks)}")
    print(f"{'='*60}\n")

    for i, task in enumerate(tasks, 1):
        task_id = str(uuid4())
        sim = simulated_results[i % len(simulated_results)]

        print(f"\n{'─'*50}")
        print(f"  Task {i}/{len(tasks)}: {task}")
        print(f"{'─'*50}")

        # Simulate processing time
        elapsed = random.uniform(1.5, 8.0)
        time.sleep(min(elapsed, 2.0))  # Cap actual wait to 2s

        tools_used = [
            {
                "tool_name": t,
                "parameters": {"input": task},
                "result": {"output": f"Result from {t}"},
                "latency_ms": random.uniform(50, 500),
            }
            for t in sim["tools"]
        ]

        tokens = {
            "prompt_tokens": random.randint(200, 800),
            "completion_tokens": random.randint(100, 400),
        }
        cost = (tokens["prompt_tokens"] * 0.00000015) + (tokens["completion_tokens"] * 0.0000006)

        print(f"  📊 Result: {sim['answer'][:100]}")
        print(f"  ⏱️  Duration: {elapsed:.1f}s | Tools: {len(tools_used)} | Cost: ${cost:.4f}")

        # Simulated trace steps
        trace_steps = [
            {
                "step_index": 0,
                "step_type": "llm_call",
                "content": f"Thought: I should check {t} for {task}",
                "tokens": random.randint(50, 200),
                "duration_ms": random.randint(400, 1200)
            }
            for t in sim["tools"]
        ]
        # Add tool results to trace
        for j, t in enumerate(sim["tools"]):
            trace_steps.append({
                "step_index": j + len(sim["tools"]),
                "step_type": "tool_result",
                "content": f"Result from {t}: {sim['answer'][:50]}...",
                "tokens": 0,
                "duration_ms": random.randint(100, 600)
            })

        atmk.send_frame(
            task_id=task_id,
            cohort_id=cohort_id,
            outcome=sim["outcome"],
            final_answer=sim["answer"],
            tools_invoked=tools_used,
            reasoning_trace=f"Simulated reasoning for: {task}",
            trace_steps=trace_steps,
            token_usage=tokens,
            api_costs_usd=cost,
            wall_clock_secs=elapsed,
        )

        if i < len(tasks):
            time.sleep(1)

    print(f"\n{'='*60}")
    print(f"  ✅ All {len(tasks)} tasks complete!")
    print(f"  📡 View live results: http://localhost:3000")
    print(f"{'='*60}\n")


# ─── Main ────────────────────────────────────────────────────────────────────

DEMO_TASKS = [
    "What is Python and who created it?",
    "Calculate sqrt(144) and then cube the result",
    "What is LangChain and what are its key features?",
    "Generate a SHA-256 hash of the string 'ATMK Agent Telemetry'",
    "Analyze this text for sentiment: 'The new AI model is excellent and shows amazing performance in benchmarks'",
    "What are the key facts about climate change and the Paris Agreement?",
    "What is quantum computing and how does Shor's algorithm work?",
    "Explain how neural networks learn through backpropagation",
    "Calculate the compound interest on $10000 at 5% for 10 years",
    "Search for information about blockchain technology and summarize it",
]


def main():
    parser = argparse.ArgumentParser(description="ATMK Live Agent Demo")
    parser.add_argument("--simulate", action="store_true", help="Run in simulated mode (no OpenAI key needed)")
    parser.add_argument("--gateway", default="http://localhost:8080", help="ATMK gateway URL")
    parser.add_argument("--cohort", default="langchain-fleet", help="Cohort ID for this agent group")
    parser.add_argument("--tasks", type=int, default=10, help="Number of tasks to run")
    args = parser.parse_args()

    atmk = ATMKTelemetryClient(gateway_url=args.gateway)
    tasks = DEMO_TASKS[:args.tasks]

    if args.simulate:
        run_simulated_agent(tasks, atmk, args.cohort)
    else:
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            print("\n⚠️  No OPENAI_API_KEY found. Running in simulated mode.")
            print("   Set OPENAI_API_KEY env var for real LangChain agent, or use --simulate\n")
            run_simulated_agent(tasks, atmk, args.cohort)
        else:
            run_openai_agent(tasks, atmk, args.cohort)


if __name__ == "__main__":
    main()
