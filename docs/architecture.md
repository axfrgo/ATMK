# ATMK: Architecture Overview

ATMK (Agent Telemetry & Memory Kit) is designed as a high-performance, model-neutral memory layer for AI agents.

## The Strategy Feedback Loop

ATMK operates on a three-stage lifecycle:

1.  **Ingestion**: Agents send raw telemetry (traces, tool calls, costs) to the `core-engine`.
2.  **Extraction**: The `strategy-engine` hashes reasoning patterns and identifies "winners" based on success/cost/latency.
3.  **Recommendation**: Subsequent agents request the "optimal" strategy for a given task domain.

## Key Components

### 1. Strategy Genealogy (The DAG)
Every discovered strategy is indexed in a Directed Acyclic Graph. 
- **Lineage**: When an agent improves upon an existing pattern, ATMK records a parent-child relationship.
- **Deltas**: We track success/cost deltas across the genealogy to prove intelligence evolution.

### 2. The Recommender
A weighted scoring engine that evaluates:
- **Success Rate**: Historical reliability.
- **Efficiency**: Token usage and API cost.
- **Latency**: Wall-clock time for execution.

### 3. Model Neutrality
ATMK is decoupled from specific LLM providers. By hashing the *reasoning pattern* (the sequence and intent of tool calls) rather than raw text, we capture intelligence that transcends individual models.

## Deployment Topology
ATMK is a stateless service backed by a high-performance persistence layer (SQLite for foundation, PostgreSQL/vector for scale). It is designed to sit between your Agent SDK and your Model Provider.
