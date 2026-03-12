"""
ATMK: Collective Intelligence "Holy Shit" Demo
----------------------------------------------
Scenario:
1. Agent A (The Explorer) attempts a complex task using a generic strategy.
2. ATMK extracts a high-performance reasoning pattern from the successful trace.
3. Agent B (The Inheritor) attempts the same task.
4. ATMK automatically recommends the evolved strategy.

RESULT: Instant fleet-wide intelligence upgrade.
"""

import time
import random

# Mock ATMK SDK for standalone demonstration
class ATMK_SDK:
    def __init__(self):
        self.knowledge_base = {} # Simulated cloud registry
        print("--- ATMK Registry Initialized ---")

    def recommend(self, task):
        return self.knowledge_base.get(task, "generic_search_v1")

    def record_success(self, task, strategy_id, success_rate):
        if task not in self.knowledge_base or success_rate > 0.8:
             self.knowledge_base[task] = strategy_id
             print(f"[ATMK] NEW DOMINANT STRATEGY DISCOVERED: {strategy_id} for '{task}'")
             print(f"[ATMK] Strategy Genealogy updated. Root: {strategy_id}")

def run_demo():
    atmk = ATMK_SDK()
    
    print("\n[PHASE 1] AGENT A: THE EXPLORER")
    print("Task: 'Market Analysis for Post-Quantum Encryption'")
    print("Using: generic_search_v1")
    time.sleep(1)
    
    # Simulation: Agent A finds a better way through trial and error
    print("Agent A encountered hallucinations in generic search...")
    print("Agent A switched to 'recursive_verification' pattern...")
    time.sleep(1)
    
    success_rate_a = 0.62
    print(f"AGENT A RESULT: Success {success_rate_a*100}% (Sub-optimal)")
    
    # ATMK Observes and extracts the winning pattern
    atmk.record_success("market_analysis", "recursive_verification_x9", success_rate=0.91)
    
    print("\n" + "="*40)
    print("[PHASE 2] AGENT B: THE INHERITOR")
    print("Task: 'Market Analysis for Post-Quantum Encryption'")
    
    # Agent B automatically gets the best strategy from the collective
    evolved_strategy = atmk.recommend("market_analysis")
    print(f"ATMK RECOMMENDED: {evolved_strategy} (Intelligence found in fleet memory)")
    
    time.sleep(1)
    print(f"Agent B executing with inherited pattern '{evolved_strategy}'...")
    
    success_rate_b = 0.91
    print(f"AGENT B RESULT: Success {success_rate_b*100}% (OPTIMAL)")
    
    print("\n" + "="*40)
    print("STRATEGIC IMPACT SUMMARY:")
    print(f"Fleet Success Rate Jump: +{(success_rate_b - success_rate_a)*100:.0f}%")
    print(f"Discovery Time Offset: -100% (Instant Intelligence)")
    print("Conclusion: ATMK turns every agent event into a permanent asset.")

if __name__ == "__main__":
    run_demo()
