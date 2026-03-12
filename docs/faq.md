# ATMK: Technical FAQ

Building the future of agentic infrastructure.

## 1. What exactly is ATMK?
ATMK is a "Collective Intelligence Layer" for AI agents. While traditional telemetry tools (like LangSmith or Arize) focus on observability, ATMK focus on **reuse**. It identifies successful reasoning patterns from one agent run and makes them available to every other agent in your fleet.

## 2. How is it "Model Neutral"?
ATMK doesn't index raw text; it indexes the **Strategy Pattern**. This consists of the sequence of tool calls, the metadata of the intent, and the outcome structure. This pattern remains effective even if you switch your underlying model from GPT-4 to Claude 3.5.

## 3. Does this replace my existing Agent Framework?
No. ATMK is designed to be an **augment**. Whether you use CrewAI, LangChain, or custom Python agents, you integrate ATMK via a simple "recommend/record" loop.

## 4. Is my data secure?
Yes. ATMK is designed to be self-hosted. By default, intelligence remains within your infrastructure. When used in "Collective Mode," only anonymized strategy hashes (the metadata of tool sequences) are shared—never your private prompts or customer data.

## 5. What is a "Strategy Genealogy"?
It's the family tree of an agent's intelligence. If Agent A uses a strategy and Agent B modifies one tool call to achieve a better result, ATMK creates a "Child Node" in the DAG. This allows you to visualize and audit exactly how your agents are getting smarter over time.

## 6. Can I scale this to millions of events?
Absolutely. The `core-engine` is written in Rust and optimized for high-concurrency ingestion. In our internal benchmarks, it handles over 10,000 events/minute with sub-10ms recommendation latency.

## 7. How do I get involved?
Check out our [Quickstart Guide](quickstart.md) or join the community on [GitHub](https://github.com/axfrgo/ATMK).
