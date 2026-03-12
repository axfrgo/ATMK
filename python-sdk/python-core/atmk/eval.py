"""
ATMK Eval Framework
===================
Assertion-based evaluation system for agent quality regression testing.

Usage:
    from atmk.eval import EvalSuite, Assertion

    suite = EvalSuite("Math Agent Tests")
    suite.add_case(
        name="basic_add",
        task="What is 2+2?",
        assertions=[
            Assertion.contains("4"),
            Assertion.cost_lt(0.01),
            Assertion.latency_lt(5000),
        ]
    )
    results = suite.run(agent_fn=my_agent)
    results.summary()
"""

import time
import json
import re
import logging
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger("atmk")


@dataclass
class AssertionResult:
    """Result of a single assertion check."""
    name: str
    passed: bool
    expected: str
    actual: str
    message: str = ""


@dataclass
class EvalCaseResult:
    """Result of evaluating a single test case."""
    name: str
    task: str
    answer: str
    cost: float
    latency_ms: int
    tokens: int
    assertions: List[AssertionResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(a.passed for a in self.assertions)

    @property
    def score(self) -> float:
        if not self.assertions:
            return 1.0
        return sum(1 for a in self.assertions if a.passed) / len(self.assertions)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "task": self.task,
            "answer": self.answer[:200],
            "cost": self.cost,
            "latency_ms": self.latency_ms,
            "tokens": self.tokens,
            "passed": self.passed,
            "score": self.score,
            "assertions": [
                {"name": a.name, "passed": a.passed, "expected": a.expected, "actual": a.actual, "message": a.message}
                for a in self.assertions
            ],
        }


class Assertion:
    """Factory for creating assertion checks."""

    def __init__(self, name: str, check_fn: Callable, expected: str = ""):
        self.name = name
        self.check_fn = check_fn
        self.expected = expected

    def evaluate(self, answer: str, cost: float, latency_ms: int, tokens: int) -> AssertionResult:
        try:
            passed, actual, message = self.check_fn(answer, cost, latency_ms, tokens)
            return AssertionResult(
                name=self.name,
                passed=passed,
                expected=self.expected,
                actual=actual,
                message=message,
            )
        except Exception as e:
            return AssertionResult(
                name=self.name,
                passed=False,
                expected=self.expected,
                actual=f"ERROR: {e}",
                message=str(e),
            )

    @staticmethod
    def contains(substring: str) -> "Assertion":
        """Assert the answer contains a substring."""
        def check(answer, cost, latency_ms, tokens):
            found = substring.lower() in answer.lower()
            return found, f"{'Found' if found else 'Not found'}", ""
        return Assertion(f"contains('{substring}')", check, f"contains '{substring}'")

    @staticmethod
    def not_contains(substring: str) -> "Assertion":
        """Assert the answer does NOT contain a substring."""
        def check(answer, cost, latency_ms, tokens):
            found = substring.lower() not in answer.lower()
            return found, f"{'Not found' if found else 'Found'}", ""
        return Assertion(f"not_contains('{substring}')", check, f"not contains '{substring}'")

    @staticmethod
    def cost_lt(max_cost: float) -> "Assertion":
        """Assert the API cost is below a threshold."""
        def check(answer, cost, latency_ms, tokens):
            return cost < max_cost, f"${cost:.4f}", f"Limit: ${max_cost:.4f}"
        return Assertion(f"cost_lt(${max_cost})", check, f"< ${max_cost}")

    @staticmethod
    def latency_lt(max_ms: int) -> "Assertion":
        """Assert the latency is below a threshold (in ms)."""
        def check(answer, cost, latency_ms, tokens):
            return latency_ms < max_ms, f"{latency_ms}ms", f"Limit: {max_ms}ms"
        return Assertion(f"latency_lt({max_ms}ms)", check, f"< {max_ms}ms")

    @staticmethod
    def tokens_lt(max_tokens: int) -> "Assertion":
        """Assert total tokens are below a threshold."""
        def check(answer, cost, latency_ms, tokens):
            return tokens < max_tokens, f"{tokens}", f"Limit: {max_tokens}"
        return Assertion(f"tokens_lt({max_tokens})", check, f"< {max_tokens}")

    @staticmethod
    def json_valid() -> "Assertion":
        """Assert the answer is valid JSON."""
        def check(answer, cost, latency_ms, tokens):
            try:
                json.loads(answer)
                return True, "Valid JSON", ""
            except json.JSONDecodeError as e:
                return False, "Invalid JSON", str(e)
        return Assertion("json_valid()", check, "valid JSON")

    @staticmethod
    def regex_match(pattern: str) -> "Assertion":
        """Assert the answer matches a regex pattern."""
        def check(answer, cost, latency_ms, tokens):
            match = bool(re.search(pattern, answer))
            return match, f"{'Matched' if match else 'No match'}", ""
        return Assertion(f"regex_match('{pattern}')", check, f"matches /{pattern}/")

    @staticmethod
    def min_length(length: int) -> "Assertion":
        """Assert the answer has at least N characters."""
        def check(answer, cost, latency_ms, tokens):
            return len(answer) >= length, f"{len(answer)} chars", f"Minimum: {length}"
        return Assertion(f"min_length({length})", check, f">= {length} chars")


@dataclass
class EvalCase:
    """A single evaluation test case."""
    name: str
    task: str
    assertions: List[Assertion] = field(default_factory=list)


@dataclass
class EvalSuiteResult:
    """Aggregate results from running an eval suite."""
    suite_name: str
    cases: List[EvalCaseResult] = field(default_factory=list)
    duration_ms: int = 0

    @property
    def total_cases(self) -> int:
        return len(self.cases)

    @property
    def passed_cases(self) -> int:
        return sum(1 for c in self.cases if c.passed)

    @property
    def failed_cases(self) -> int:
        return self.total_cases - self.passed_cases

    @property
    def pass_rate(self) -> float:
        if not self.cases:
            return 0.0
        return self.passed_cases / self.total_cases * 100

    @property
    def avg_score(self) -> float:
        if not self.cases:
            return 0.0
        return sum(c.score for c in self.cases) / len(self.cases)

    def summary(self):
        """Print a formatted summary of eval results."""
        print(f"\n{'='*60}")
        print(f"  ATMK Eval Suite: {self.suite_name}")
        print(f"{'='*60}")
        print(f"  Total: {self.total_cases} | ✅ Passed: {self.passed_cases} | ❌ Failed: {self.failed_cases}")
        print(f"  Pass Rate: {self.pass_rate:.1f}% | Avg Score: {self.avg_score:.2f}")
        print(f"  Duration: {self.duration_ms}ms")
        print(f"{'─'*60}")

        for case in self.cases:
            status = "✅" if case.passed else "❌"
            print(f"  {status} {case.name} (score: {case.score:.2f})")
            for a in case.assertions:
                icon = "  ✓" if a.passed else "  ✗"
                print(f"    {icon} {a.name}: {a.actual}")

        print(f"{'='*60}\n")

    def to_dict(self) -> dict:
        return {
            "suite_name": self.suite_name,
            "total_cases": self.total_cases,
            "passed": self.passed_cases,
            "failed": self.failed_cases,
            "pass_rate": self.pass_rate,
            "avg_score": self.avg_score,
            "duration_ms": self.duration_ms,
            "cases": [c.to_dict() for c in self.cases],
        }


class EvalSuite:
    """
    Evaluation suite for agent quality testing.

    Usage:
        suite = EvalSuite("My Agent Tests")
        suite.add_case("basic", "What is 2+2?", [Assertion.contains("4")])
        results = suite.run(agent_fn=my_agent_fn)
    """

    def __init__(self, name: str):
        self.name = name
        self.cases: List[EvalCase] = []

    def add_case(self, name: str, task: str, assertions: List[Assertion]):
        """Add a test case to the suite."""
        self.cases.append(EvalCase(name=name, task=task, assertions=assertions))

    def run(
        self,
        agent_fn: Callable[[str], str],
        cost_fn: Callable[[str], float] = None,
        token_fn: Callable[[str], int] = None,
    ) -> EvalSuiteResult:
        """
        Run all test cases against an agent function.

        Args:
            agent_fn: Function that takes a task string and returns an answer string
            cost_fn: Optional function to get cost for a task (defaults to 0)
            token_fn: Optional function to get tokens for a task (defaults to 0)
        """
        start = time.time()
        result = EvalSuiteResult(suite_name=self.name)

        for case in self.cases:
            case_start = time.time()

            try:
                answer = agent_fn(case.task)
            except Exception as e:
                answer = f"ERROR: {str(e)}"

            latency_ms = int((time.time() - case_start) * 1000)
            cost = cost_fn(case.task) if cost_fn else 0.0
            tokens = token_fn(case.task) if token_fn else 0

            assertion_results = [
                a.evaluate(answer, cost, latency_ms, tokens)
                for a in case.assertions
            ]

            result.cases.append(EvalCaseResult(
                name=case.name,
                task=case.task,
                answer=answer,
                cost=cost,
                latency_ms=latency_ms,
                tokens=tokens,
                assertions=assertion_results,
            ))

        result.duration_ms = int((time.time() - start) * 1000)
        return result
