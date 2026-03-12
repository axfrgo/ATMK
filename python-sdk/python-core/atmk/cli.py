"""
ATMK CLI
========
Command-line interface for ATMK operations.

Usage:
    python -m atmk status
    python -m atmk keys create --name "prod-key"
    python -m atmk keys list
    python -m atmk eval --config eval.yaml
"""

import argparse
import sys
import json
import logging
from atmk.client import ATMKClient

logger = logging.getLogger("atmk")


def cmd_status(args):
    """Check ATMK gateway health."""
    client = ATMKClient(gateway_url=args.gateway, api_key=args.api_key)
    if client.health_check():
        stats = client.get_stats()
        print(f"✅ ATMK Gateway is online at {client.gateway_url}")
        if stats and stats.get("data"):
            d = stats["data"]
            print(f"   Runs: {d.get('total_runs', 0)}")
            print(f"   Strategies: {d.get('total_strategies', 0)}")
            print(f"   Success Rate: {d.get('success_rate', 0)}%")
    else:
        print(f"❌ ATMK Gateway is unreachable at {client.gateway_url}")
        sys.exit(1)


def cmd_keys_create(args):
    """Create a new API key."""
    client = ATMKClient(gateway_url=args.gateway, api_key=args.api_key)
    key = client.create_key(args.name)
    if key:
        print(f"✅ API Key created: {key}")
        print(f"   ⚠️  Save this key — it won't be shown again!")
    else:
        print("❌ Failed to create API key")
        sys.exit(1)


def cmd_keys_list(args):
    """List active API keys."""
    client = ATMKClient(gateway_url=args.gateway, api_key=args.api_key)
    keys = client.list_keys()
    if keys:
        print(f"\n{'Name':<25} {'Prefix':<20} {'Created'}")
        print("─" * 65)
        for k in keys:
            print(f"{k.get('name', ''):<25} {k.get('key_prefix', ''):<20} {k.get('created_at', '')}")
    else:
        print("No active API keys found.")


def cmd_eval(args):
    """Run an eval suite from a config file."""
    import yaml

    client = ATMKClient(gateway_url=args.gateway, api_key=args.api_key)

    try:
        with open(args.config, "r") as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"❌ Config file not found: {args.config}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Failed to parse config: {e}")
        sys.exit(1)

    from atmk.eval import EvalSuite, Assertion

    suite = EvalSuite(config.get("name", "Unnamed Suite"))

    assertion_map = {
        "contains": Assertion.contains,
        "not_contains": Assertion.not_contains,
        "cost_lt": Assertion.cost_lt,
        "latency_lt": Assertion.latency_lt,
        "tokens_lt": Assertion.tokens_lt,
        "json_valid": lambda: Assertion.json_valid(),
        "regex_match": Assertion.regex_match,
        "min_length": Assertion.min_length,
    }

    for case in config.get("cases", []):
        assertions = []
        for a in case.get("assertions", []):
            a_type = a.get("type")
            a_value = a.get("value")
            if a_type in assertion_map:
                if a_value is not None:
                    assertions.append(assertion_map[a_type](a_value))
                else:
                    assertions.append(assertion_map[a_type]())

        suite.add_case(
            name=case.get("name", "unnamed"),
            task=case.get("task", ""),
            assertions=assertions,
        )

    # Simple agent: just echo the task (for testing the eval pipeline)
    def simple_agent(task):
        return f"Simulated answer for: {task}"

    results = suite.run(agent_fn=simple_agent)
    results.summary()

    # Output JSON for CI/CD integration
    if args.output:
        with open(args.output, "w") as f:
            json.dump(results.to_dict(), f, indent=2)
        print(f"📄 Results saved to {args.output}")


def main():
    parser = argparse.ArgumentParser(
        prog="atmk",
        description="ATMK — Agent Telemetry & Memory Kit CLI",
    )
    parser.add_argument("--gateway", default="http://localhost:8080", help="ATMK gateway URL")
    parser.add_argument("--api-key", default="atmk_sk_test", help="API key")

    subparsers = parser.add_subparsers(dest="command")

    # status
    sub_status = subparsers.add_parser("status", help="Check gateway health")
    sub_status.set_defaults(func=cmd_status)

    # keys
    sub_keys = subparsers.add_parser("keys", help="API key management")
    keys_sub = sub_keys.add_subparsers(dest="keys_command")

    sub_keys_create = keys_sub.add_parser("create", help="Create a new key")
    sub_keys_create.add_argument("--name", required=True, help="Key name")
    sub_keys_create.set_defaults(func=cmd_keys_create)

    sub_keys_list = keys_sub.add_parser("list", help="List active keys")
    sub_keys_list.set_defaults(func=cmd_keys_list)

    # eval
    sub_eval = subparsers.add_parser("eval", help="Run evaluation suite")
    sub_eval.add_argument("--config", required=True, help="Path to eval YAML config")
    sub_eval.add_argument("--output", help="Output JSON file for results")
    sub_eval.set_defaults(func=cmd_eval)

    args = parser.parse_args()

    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
