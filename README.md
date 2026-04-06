On-Chain AMM Backtesting Engine
Overview

This project designs and implements an on-chain backtesting engine for decentralized exchanges (DEXs) based on Automated Market Makers (AMMs).

Unlike traditional backtesting systems that assume frictionless execution, this system simulates realistic on-chain trading conditions, including:

AMM-based pricing (constant product model)
Slippage and price impact
Liquidity constraints
Transaction fees
Gas costs

The goal of this project is to analyze and improve DeFi trading strategies by accurately modeling execution behavior in decentralized environments.

Motivation

Traditional backtesting frameworks are designed for centralized exchanges and rely on unrealistic assumptions:

Infinite liquidity
No slippage
Negligible transaction costs

However, in DeFi systems such as Uniswap:

Prices are determined by liquidity pools
Trades affect prices (price impact)
Execution includes fees and gas costs
Transactions are public and subject to MEV risks

This project bridges this gap by building a realistic execution simulation framework for AMM-based trading.

System Architecture

The system is modular and consists of the following components:

Data Layer
    ↓
AMM / Market Layer
    ↓
Execution Engine
    ↓
Strategy Module
    ↓
Portfolio Module
    ↓
Backtesting Engine
    ↓
Analytics & Evaluation
Project Structure
onchain-amm-backtester/
├── README.md
├── requirements.txt
├── config/
│   ├── default.yaml
│   └── experiment.yaml
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── sample/
│
├── notebooks/
│   └── exploratory_analysis.ipynb
│
├── results/
│   ├── trades/
│   ├── equity/
│   ├── figures/
│   └── reports/
│
├── scripts/
│   ├── run_backtest.py
│   ├── run_experiment.py
│   └── prepare_data.py
│
├── src/
│   ├── data/
│   │   ├── loader.py
│   │   ├── preprocess.py
│   │   └── schema.py
│   │
│   ├── amm/
│   │   ├── pool.py
│   │   ├── pricing.py
│   │   └── fees.py
│   │
│   ├── execution/
│   │   ├── engine.py
│   │   ├── orders.py
│   │   ├── fills.py
│   │   └── gas.py
│   │
│   ├── strategy/
│   │   ├── base.py
│   │   ├── buy_and_hold.py
│   │   ├── moving_average.py
│   │   └── threshold.py
│   │
│   ├── portfolio/
│   │   ├── account.py
│   │   ├── position.py
│   │   ├── ledger.py
│   │   └── valuation.py
│   │
│   ├── backtest/
│   │   ├── runner.py
│   │   ├── event_loop.py
│   │   └── snapshot.py
│   │
│   ├── analytics/
│   │   ├── metrics.py
│   │   ├── slippage_analysis.py
│   │   └── comparison.py
│   │
│   └── utils/
│       ├── logger.py
│       ├── time.py
│       └── io.py
│
└── tests/
    ├── test_pool.py
    ├── test_execution.py
    ├── test_portfolio.py
    └── test_backtest.py
Module Description
1. Data Layer (src/data/)

Handles data ingestion and preprocessing.

loader.py: Loads historical price data and configuration
preprocess.py: Cleans and formats time-series data
schema.py: Defines standardized data structures (bars, trades, snapshots)
2. AMM Layer (src/amm/)

Implements the Automated Market Maker logic.

pool.py: Core AMM pool (constant product model: x * y = k)
pricing.py: Price calculation and slippage modeling
fees.py: Fee computation (LP fee, protocol fee)

This module is responsible for simulating how prices evolve based on liquidity.

3. Execution Engine (src/execution/)

Simulates on-chain transaction execution.

engine.py: Main execution engine
orders.py: Order definitions (market swaps)
fills.py: Execution results (amount out, price, slippage)
gas.py: Gas cost models

This layer converts strategy signals into realistic trade outcomes.

4. Strategy Module (src/strategy/)

Defines trading strategies.

base.py: Abstract strategy interface
buy_and_hold.py: Baseline strategy
moving_average.py: Trend-following strategy
threshold.py: Simple signal-based strategy

Strategies generate trade signals, not executions.

5. Portfolio Module (src/portfolio/)

Tracks asset holdings and performance.

account.py: Balances and account state
position.py: Token positions
ledger.py: Transaction history
valuation.py: Portfolio valuation and equity tracking

This module maintains the full trading state.

6. Backtesting Engine (src/backtest/)

Coordinates the entire simulation.

runner.py: Main backtest runner
event_loop.py: Time-step simulation loop
snapshot.py: State recording

This is the core driver that connects all components.

7. Analytics (src/analytics/)

Evaluates performance and system behavior.

metrics.py: Return, Sharpe ratio, drawdown
slippage_analysis.py: Slippage vs trade size/liquidity
comparison.py: AMM vs traditional backtesting comparison
8. Utilities (src/utils/)

Shared helper functions (logging, time handling, file I/O).

Core Workflow

The system operates as follows:

1. Load historical data
2. Initialize AMM pool and portfolio
3. For each time step:
    - Strategy generates signal
    - Execution engine simulates trade
    - Portfolio updates state
    - Snapshot is recorded
4. Compute performance metrics
5. Generate analysis results
Key Features
Realistic AMM-based trade execution
Slippage and liquidity modeling
Gas cost integration
Modular and extensible design
Strategy evaluation under DeFi constraints
Scope
Included
Constant product AMM simulation
Strategy backtesting with execution constraints
Fee and gas modeling
Performance evaluation
Not Included
Smart contract deployment
Real-time blockchain interaction
Advanced MEV modeling
Uniswap v3 concentrated liquidity
Future Extensions
Multi-pool routing
MEV simulation (front-running, sandwich attacks)
Uniswap v3 liquidity modeling
Reinforcement learning for execution optimization
Cross-chain arbitrage simulation