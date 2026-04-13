from typing import TypedDict, Annotated, List, Dict
from langgraph.graph import StateGraph, END
from agents.defi_agents import PortfolioStrategistAgent, RiskGuardAgent, YieldExecutorAgent
from blockchain.manager import BlockchainManager
from blockchain.logger import DeFiLogger
from quant.analysis import QuantAnalyzer

class AgentState(TypedDict):
    opportunities: List[Dict]
    current_portfolio: Dict
    strategy_plan: str
    risk_verification: str
    wallet_balance: float
    gas_price: float
    network_health: Dict
    ml_analysis: Dict
    execution_steps: str
    status: str # "DISCOVERING", "PLANNING", "VERIFYING", "EXECUTING", "COMPLETED"

class DeFiOrchestrator:
    def __init__(self):
        self.blockchain = BlockchainManager()
        self.logger = DeFiLogger()
        self.strategist = PortfolioStrategistAgent()
        self.risk_guard = RiskGuardAgent()
        self.executor = YieldExecutorAgent()
        
        self.workflow = StateGraph(AgentState)
        self._setup_graph()

    def _setup_graph(self):
        self.workflow.add_node("discover_opportunities", self.node_discover)
        self.workflow.add_node("plan_strategy", self.node_plan)
        self.workflow.add_node("verify_risk", self.node_verify)
        self.workflow.add_node("execute_yield", self.node_execute)

        self.workflow.set_entry_point("discover_opportunities")
        
        self.workflow.add_edge("discover_opportunities", "plan_strategy")
        self.workflow.add_edge("plan_strategy", "verify_risk")
        self.workflow.add_conditional_edges(
            "verify_risk",
            self.should_execute,
            {
                "continue": "execute_yield",
                "end": END
            }
        )
        self.workflow.add_edge("execute_yield", END)
        
        self.app = self.workflow.compile()

    def node_discover(self, state: AgentState):
        quant = QuantAnalyzer()
        opportunities = quant.discover_opportunities()
        network_health = quant.get_network_health()
        onchain_portfolio = self.blockchain.get_onchain_portfolio()
        gas = self.blockchain.get_gas_price()
        ml_analysis = quant.get_analysis()
        
        return {
            **state,
            "opportunities": opportunities,
            "network_health": network_health,
            "ml_analysis": ml_analysis,
            "current_portfolio": onchain_portfolio,
            "wallet_balance": onchain_portfolio["wallet"]["eth_balance"],
            "gas_price": gas,
            "status": "PLANNING"
        }

    def node_plan(self, state: AgentState):
        plan = self.strategist.plan_strategy(
            state["opportunities"], 
            state["current_portfolio"],
            state["network_health"]
        )
        return {
            **state,
            "strategy_plan": plan,
            "status": "VERIFYING"
        }

    def node_verify(self, state: AgentState):
        verification = self.risk_guard.verify_strategy(
            state["strategy_plan"], 
            state["wallet_balance"], 
            state["gas_price"]
        )
        
        # More robust approval check
        is_approved = "APPROVED" in verification.upper() and "REJECTED" not in verification.upper()
        status = "EXECUTING" if is_approved else "COMPLETED"
        
        # Initialize execution steps with a status message if not approved
        execution_steps = state.get("execution_steps", "")
        if not is_approved:
            execution_steps = "### 🛑 Risk Guard Notice\nExecution has been halted because the proposed strategy was not approved by the Risk Guard. \n\n**Reasoning:** Please review the Risk Guard's report above for safety concerns or high-fee warnings."
            
        return {
            **state,
            "risk_verification": verification,
            "execution_steps": execution_steps,
            "status": status
        }

    def node_execute(self, state: AgentState):
        steps = self.executor.build_transactions(state["strategy_plan"])
        return {
            **state,
            "execution_steps": steps,
            "status": "COMPLETED"
        }

    def should_execute(self, state: AgentState):
        if state["status"] == "EXECUTING":
            return "continue"
        return "end"

    def run(self, goal="Maximize Yield"):
        initial_state = {
            "opportunities": [],
            "current_portfolio": {},
            "strategy_plan": "",
            "risk_verification": "",
            "wallet_balance": 0.0,
            "gas_price": 0.0,
            "network_health": {},
            "ml_analysis": {},
            "execution_steps": "",
            "status": "DISCOVERING"
        }
        return self.app.invoke(initial_state)
