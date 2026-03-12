# ATMK: 10-Second Quickstart

Get your agent fleet up and running with collective intelligence in seconds.

## 1. Install

```bash
pip install atmk
```

## 2. Connect to the Collective Memory

```python
from atmk import StrategyHub

# Connect to your local or cloud core-engine
hub = StrategyHub(api_key="your_atmk_sk")
```

## 3. The Recommender Loop

Instead of hard-coding prompts, let ATMK provide the optimal strategy for the task:

```python
# Query the collective for the best strategy
strategy = hub.recommend(task_type="market_research")

# Execute with inherited intelligence
# strategy.tool_chain -> ['search', 'validate', 'summarize']
result = my_agent.run(tools=strategy.tool_chain)
```

## 4. Record & Evolve

Contribute your agent's performance back to the network:

```python
hub.record_outcome(
    strategy_id=strategy.id,
    outcome="success", 
    cost=0.012
)
```

**That's it.** Your agent is now part of the collective. Future agents will learn from this run automatically.
