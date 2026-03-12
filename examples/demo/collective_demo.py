"""
Collective Intelligence Demo
============================
Simulates multiple agents learning and sharing strategies for a 'Market Research' task.
"""

import time
import random
from atmk import ATMKClient, StrategyHub, trace

def main():
    print("🚀 Initializing ATMK Collective Intelligence Demo...")
    client = ATMKClient(api_key="atmk_sk_test")
    hub = StrategyHub(client)

    task_type = "market_research"
    agent_id = f"researcher-{random.randint(100, 999)}"

    # 1. Ask for a recommendation
    print(f"[{agent_id}] Querying StrategyHub for '{task_type}' strategies...")
    recommendation = hub.recommend(task_type=task_type)
    print(f"[{agent_id}] Raw recommendation response: {recommendation}")

    if recommendation:
        print(f"[{agent_id}] 💡 Recommendation received!")
        print(f"   Strategy ID: {recommendation['strategy_id']}")
        print(f"   Tool Chain:  {' → '.join(recommendation['tool_chain'])}")
        print(f"   Rationale:   {recommendation['rationale']}")
        strategy_id = recommendation['strategy_id']
    else:
        print(f"[{agent_id}] ⚪ No existing strategies found. Proceeding with trial and error.")
        strategy_id = None

    # 2. Simulate task execution with the strategy
    print(f"[{agent_id}] Executing task...")
    
    @trace("web_search", client=client)
    def search(q):
        time.sleep(0.5)
        return f"Results for {q}"

    @trace("summarize", client=client)
    def summarize(data):
        time.sleep(0.3)
        return "Clean summary"

    search("AI market trends 2026")
    summarize("Search data")

    # 3. Record outcome - this will evolve the strategy or create a new lineage
    print(f"[{agent_id}] Recording task completion...")
    client.record_task(
        task_id=f"task-{random.randint(1000, 9999)}",
        task_type=task_type,
        cohort_id="research-fleet",
        outcome="success",
        final_answer="The AI market is projected to grow by 40% in 2026.",
        api_costs_usd=random.uniform(0.01, 0.05),
        wall_clock_secs=random.uniform(1.0, 3.0),
    )
    print("✅ Done. Run this script multiple times to see strategy evolution!")

if __name__ == "__main__":
    main()
