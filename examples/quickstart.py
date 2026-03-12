"""
ATMK Quickstart Example
-----------------------
This example demonstrates the "10-second onboarding" experience for ATMK.
It shows how an agent can connect to the collective intelligence network
to download and record high-performance strategies.

Strategic Goal: Turn every agent deployment into a learning opportunity.
"""

# In production: pip install atmk-sdk
# For this demo, we mock the core SDK interaction
class MockStrategyHub:
    def __init__(self, api_key: str):
        self.api_key = api_key
        print(f"[ATMK] Connected to Collective Intelligence (Key: {api_key[:8]}...)")

    def recommend(self, task_type: str):
        """Strategic lookup for the best performing pattern for this task."""
        print(f"[ATMK] Looking up global patterns for '{task_type}'...")
        # Simulating a high-performing strategy return
        return {
            "id": 104,
            "pattern": "recursive_verification",
            "tool_chain": ["web_search", "cross_reference", "summarize"],
            "expected_success": 0.89
        }

    def record_outcome(self, strategy_id: int, outcome: str, cost: float):
        """Contribute back to the collective wisdom after agent execution."""
        print(f"[ATMK] Recording {outcome} for Strategy #{strategy_id}. Learning from event...")
        print(f"[ATMK] Intelligence updated. Global ROI: +0.2%")

def run_agent():
    # 1. Connect to the Collective Memory
    hub = MockStrategyHub(api_key="atmk_sk_demo_12345")

    # 2. Get a recommended strategy for a specific domain
    strategy = hub.recommend(task_type="market_analysis")
    
    # --- Agent logic would run here using the strategy ---
    print(f"Agent executing with '{strategy['pattern']}' tool-chain...")
    # -----------------------------------------------------

    # 3. Record outcome to evolve the global strategy graph
    hub.record_outcome(
        strategy_id=strategy["id"], 
        outcome="success", 
        cost=0.012
    )

if __name__ == "__main__":
    run_agent()
    print("\n[SUCCESS] ATMK integration demonstrated. This agent is now part of the collective.")
