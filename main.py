import sys
from dotenv import load_dotenv
from orchestrator import DeFiOrchestrator

load_dotenv()

def main():
    print("--- Starting WealthOS Autonomous DeFi Fund ---")
    
    # Get goal from command line or use default
    goal = "Maximize Yield"
    if len(sys.argv) > 1:
        goal = sys.argv[1]
    
    print(f"Active Goal: {goal}")
    
    # Initialize the orchestrator
    orchestrator = DeFiOrchestrator()
    
    # Run the agent workflow
    result = orchestrator.run(goal=goal)
    
    print("\n--- Discovery Opportunities ---")
    for opp in result.get("opportunities", [])[:3]:
        print(f"- {opp['asset'].upper()} on {opp['protocol']}: {opp['apy']}% APY (Efficiency: {opp['efficiency_score']})")
    
    print("\n--- Portfolio Strategy ---")
    print(result.get("strategy_plan"))
    
    print("\n--- Risk Guard Verification ---")
    print(result.get("risk_verification"))
    
    if result.get("status") == "COMPLETED":
        print("\n--- Autonomous Execution Steps ---")
        print(result.get("execution_steps"))

if __name__ == "__main__":
    main()
