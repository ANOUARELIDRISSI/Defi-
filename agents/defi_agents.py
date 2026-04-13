import os
from langchain_mistralai import ChatMistralAI
from dotenv import load_dotenv
from quant.analysis import QuantAnalyzer

load_dotenv()

class BaseAgent:
    def __init__(self):
        self.api_key = os.getenv("MISTRAL_API_KEY")
        self.model = ChatMistralAI(api_key=self.api_key, model="mistral-large-latest")

    def run(self, prompt):
        return self.model.invoke(prompt).content

class PortfolioStrategistAgent(BaseAgent):
    def plan_strategy(self, market_opportunities, current_portfolio, network_health=None):
        prompt = f"""
        You are an AI Portfolio Strategist for an Autonomous DeFi Wealth Fund.
        Goal: Maximize risk-adjusted yield for a user who wants "Self-Driving" finance.
        
        Current Market Opportunities (Sorted by efficiency):
        {market_opportunities}
        
        Current Portfolio:
        {current_portfolio}
        
        Blockchain Fundamentals (Network Security & Congestion):
        {network_health if network_health else "N/A"}
        
        Provide a strategic plan formatted in clean Markdown including:
        1. Use a Markdown Table for "Top 3 Rebalancing Actions" with columns: Action, From, To, Amount, Rationale.
        2. Use a Markdown Table for "Portfolio Impact" comparing Current vs Post-Rebalance APY and Risk.
        3. A "Rationale" section explaining the decision based on Market Regime, ML trends, and Network Health (e.g. adjust for high congestion or network security status).
        4. Keep it professional, concise, and high-impact for a YC pitch.
        """
        return self.run(prompt)

class RiskGuardAgent(BaseAgent):
    def verify_strategy(self, proposed_plan, wallet_balance, gas_price):
        prompt = f"""
        You are the Risk Guard for an Autonomous Wealth Fund. 
        Your job is to prevent liquidations, excessive slippage, or high-fee losses.
        
        Proposed Plan: {proposed_plan}
        Current Balance: {wallet_balance}
        Gas Price: {gas_price} Gwei
        
        Provide a Markdown formatted verification report:
        1. **DECISION**: APPROVED or REJECTED (in bold).
        2. Use a Markdown Table for "Risk Assessment" (Slippage, Fees, Smart Contract Risk).
        3. If REJECTED, provide a "Safe Alternative" section.
        4. Ensure a clean, structured look.
        """
        return self.run(prompt)

class YieldExecutorAgent(BaseAgent):
    def build_transactions(self, approved_plan):
        prompt = f"""
        You are the Yield Executor for a DeFi Wealth Fund.
        Convert the approved plan into specific protocol interactions.
        
        Plan: {approved_plan}
        
        Provide a Markdown formatted execution report:
        1. Use a Markdown Code Block for the JSON transaction steps.
        2. Use a Markdown List to explain the "Optimal Sequence" and why it was chosen.
        3. Add a "Gas Optimization" note.
        """
        return self.run(prompt)
