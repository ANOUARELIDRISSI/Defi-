# WealthOS System Diagrams (Mermaid)

## 1. High-Level System Workflow
This diagram shows the end-to-end flow from user goal to blockchain execution.

```mermaid
graph LR
    User[User Goal] --> Disc[Quant Discovery]
    Disc --> Plan[Portfolio Strategist]
    Plan --> Audit[Risk Guard]
    Audit -- REJECTED --> Plan
    Audit -- APPROVED --> Exec[Yield Executor]
    Exec --> Chain[Blockchain Protocols]
    Chain --> State[On-Chain State Update]
    State --> Disc
```

## 2. Blockchain Subsystem Interaction
This diagram details the interaction between the AI agents and the decentralized protocols.

```mermaid
graph LR
    Agent[AI Agent Core] --> Web3[Web3.py Connector]
    Web3 --> Aave[Aave: Health Factor]
    Web3 --> Uniswap[Uniswap: Slippage]
    Web3 --> Lido[Lido: PoS Rewards]
    Aave --> Decision[Risk Analysis]
    Uniswap --> Decision
    Lido --> Decision
    Decision --> Agent
```

## 3. Quant Engine Strategy Loop
This diagram shows how the Quant Engine calculates the best risk-adjusted yield.

```mermaid
graph LR
    Data[Historical Data] --> Regime[Regime Detection]
    Regime --> APY[Yield Projection]
    APY --> Risk[Slippage/Volatility]
    Risk --> Score[Efficiency Score]
    Score --> Output[Discovery Opportunity]
```
