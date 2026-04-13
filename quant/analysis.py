import pandas as pd
import numpy as np
import requests
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.neighbors import KNeighborsRegressor
from sklearn.svm import SVR
from xgboost import XGBRegressor
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from datetime import datetime
import warnings

warnings.filterwarnings("ignore")

class QuantAnalyzer:
    def __init__(self, coin_id="ethereum"):
        self.coin_id = coin_id

    def get_onchain_volatility(self, df):
        """
        Calculate volatility based on on-chain price swings (Standard Deviation).
        """
        if df is None or len(df) < 7: return 0.0
        returns = df["price"].pct_change().dropna()
        return round(returns.std() * 100, 2)

    def calculate_slippage_index(self, asset):
        """
        Simulate a "Smart Contract" slippage index for an asset based on on-chain liquidity depth.
        This represents the on-chain liquidity constraint.
        """
        liquidity_depths = {
            "ethereum": 5000000000, # $5B TVL (Mock)
            "bitcoin": 10000000000,  # $10B TVL (Mock)
            "solana": 2000000000,   # $2B TVL (Mock)
            "chainlink": 500000000, # $500M TVL (Mock)
            "aave": 800000000       # $800M TVL (Mock)
        }
        
        tvl = liquidity_depths.get(asset, 100000000) # Default $100M
        # Higher TVL = Lower Slippage Index
        return round(1 / (tvl / 100000000), 4)

    def discover_opportunities(self):
        """
        Scan multiple assets and protocols to find the best risk-adjusted yield.
        Now incorporates "On-chain Volatility" and "Liquidity Constraints".
        """
        assets = ["ethereum", "bitcoin", "solana", "chainlink", "aave"]
        opportunities = []
        
        for asset in assets:
            df = self.fetch_historical_data(asset)
            if df is None: continue
            
            regime = self.detect_market_regime(df)
            yields = self.predict_yield_stability(df, regime)
            
            # Incorporate On-chain metrics
            onchain_vol = self.get_onchain_volatility(df)
            slippage_idx = self.calculate_slippage_index(asset)
            
            # Risk-adjusted score = Yield / (Volatility * Slippage)
            # High Slippage Index (low liquidity) reduces efficiency.
            for protocol, apy in yields.items():
                score = apy / (onchain_vol * (1 + slippage_idx))
                opportunities.append({
                    "asset": asset,
                    "protocol": protocol,
                    "apy": round(apy, 2),
                    "regime": regime,
                    "risk_score": round(onchain_vol, 2),
                    "slippage_index": slippage_idx,
                    "efficiency_score": round(score, 2)
                })
        
        # Sort by efficiency
        return sorted(opportunities, key=lambda x: x["efficiency_score"], reverse=True)

    def fetch_historical_data(self, coin_id=None, days=30):
        """
        Fetch historical price data from CoinGecko.
        """
        target_id = coin_id if coin_id else self.coin_id
        try:
            url = f"https://api.coingecko.com/api/v3/coins/{target_id}/market_chart?vs_currency=usd&days={days}&interval=daily"
            response = requests.get(url)
            data = response.json()
            
            if "prices" not in data:
                return None
            
            df = pd.DataFrame(data["prices"], columns=["timestamp", "price"])
            df["date"] = pd.to_datetime(df["timestamp"], unit="ms")
            return df
        except Exception as e:
            print(f"Error fetching historical data for {target_id}: {e}")
            return None

    def calculate_indicators(self, df):
        """
        Calculate technical indicators: RSI, SMA, and MACD.
        """
        if df is None or len(df) < 26:
            return None
        
        # Simple Moving Averages
        df["sma_7"] = df["price"].rolling(window=7).mean()
        df["sma_25"] = df["price"].rolling(window=25).mean()
        
        # RSI (Relative Strength Index)
        delta = df["price"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df["rsi"] = 100 - (100 / (1 + rs))
        
        # MACD (Moving Average Convergence Divergence)
        ema_12 = df["price"].ewm(span=12, adjust=False).mean()
        ema_26 = df["price"].ewm(span=26, adjust=False).mean()
        df["macd"] = ema_12 - ema_26
        df["signal_line"] = df["macd"].ewm(span=9, adjust=False).mean()
        
        return df.iloc[-1].to_dict()

    def predict_price_movement(self, df):
        """
        Consensus Ensemble Time Series: 7-Model Suite with Dynamic Outlier Penalty.
        Models: ARIMA, Holt-Winters, Random Forest, XGBoost, SVR, Linear Regression, KNN.
        Logic: Penalizes models that deviate significantly from the median consensus.
        """
        if df is None or len(df) < 25:
            return None
        
        prices = df["price"].values
        predictions = {}

        # --- 1. Statistical Models ---
        # ARIMA (Linear Trend)
        try:
            m1 = ARIMA(prices, order=(5, 1, 0)).fit()
            predictions["ARIMA"] = m1.forecast(steps=1)[0]
        except: predictions["ARIMA"] = prices[-1]

        # Holt-Winters (Exponential Smoothing)
        try:
            m2 = ExponentialSmoothing(prices, trend='add', seasonal=None).fit()
            predictions["HoltWinters"] = m2.forecast(1)[0]
        except: predictions["HoltWinters"] = prices[-1]

        # --- 2. Machine Learning Models ---
        df["returns"] = df["price"].pct_change()
        df["volatility"] = df["returns"].rolling(window=5).std()
        df["lag_1" ] = df["price"].shift(1)
        df["lag_2"] = df["price"].shift(2)
        
        train_df = df.dropna()
        if len(train_df) < 15:
            return {"predicted_price": round(np.median(list(predictions.values())), 2), "trend": "NEUTRAL", "status": "Incomplete Data"}

        X = train_df[["lag_1", "lag_2", "volatility"]].values
        y = train_df["price"].values
        latest_X = df[["price", "lag_1", "volatility"]].tail(1).values

        # Random Forest
        try:
            m3 = RandomForestRegressor(n_estimators=50, random_state=42).fit(X, y)
            predictions["RandomForest"] = m3.predict(latest_X)[0]
        except: pass

        # XGBoost
        try:
            m4 = XGBRegressor(n_estimators=50, learning_rate=0.1).fit(X, y)
            predictions["XGBoost"] = m4.predict(latest_X)[0]
        except: pass

        # SVR
        try:
            m5 = SVR(kernel='rbf', C=1e3, gamma=0.1).fit(X, y)
            predictions["SVR"] = m5.predict(latest_X)[0]
        except: pass

        # Linear Regression (New)
        try:
            m6 = LinearRegression().fit(X, y)
            predictions["LinearRegression"] = m6.predict(latest_X)[0]
        except: pass

        # KNN (New)
        try:
            m7 = KNeighborsRegressor(n_neighbors=3).fit(X, y)
            predictions["KNN"] = m7.predict(latest_X)[0]
        except: pass

        # --- 3. Dynamic Consensus Penalty Logic ---
        pred_values = np.array(list(predictions.values()))
        median_pred = np.median(pred_values)
        
        # Penalize outliers: Models deviating > 2.5% from median are discarded
        valid_preds = []
        penalized_models = []
        
        for model, val in predictions.items():
            deviation = abs(val - median_pred) / median_pred
            if deviation < 0.025: # 2.5% Threshold
                valid_preds.append(val)
            else:
                penalized_models.append(model)
        
        # Final consensus forecast (Mean of non-penalized models)
        final_forecast = np.mean(valid_preds) if valid_preds else median_pred
        
        current_price = prices[-1]
        change_pct = ((final_forecast - current_price) / current_price) * 100
        
        return {
            "predicted_price": round(final_forecast, 2),
            "current_price": round(current_price, 2),
            "change_pct": round(change_pct, 2),
            "consensus_strength": f"{len(valid_preds)}/{len(predictions)} Models Agree",
            "penalized_count": len(penalized_models),
            "penalized_models": penalized_models,
            "trend": "BULLISH" if change_pct > 0.5 else "BEARISH" if change_pct < -0.5 else "NEUTRAL"
        }

    def detect_market_regime(self, df):
        """
        Identify current market regime: Bullish, Bearish, or Sideways/Volatile.
        """
        if df is None or len(df) < 20:
            return "UNKNOWN"
        
        # Calculate volatility (rolling std dev of returns)
        returns = df["price"].pct_change().dropna()
        volatility = returns.rolling(window=7).std().iloc[-1]
        
        # Calculate SMA crossover
        current_price = df["price"].iloc[-1]
        sma_20 = df["price"].rolling(window=20).mean().iloc[-1]
        
        if current_price > sma_20 and volatility < 0.02:
            return "STABLE_GROWTH"
        elif current_price < sma_20 and volatility > 0.03:
            return "HIGH_RISK_VOLATILE"
        elif current_price > sma_20 and volatility > 0.03:
            return "VOLATILE_BULLISH"
        else:
            return "SIDEWAYS_NEUTRAL"

    def predict_yield_stability(self, df, regime):
        """
        Predict APY stability across DeFi protocols based on market regime.
        """
        base_yields = {
            "AAVE_STABLECOIN": 4.5,
            "UNISWAP_ETH_USDC": 12.0,
            "LIDO_STAKED_ETH": 3.8
        }
        
        # Adjust yields based on regime
        if regime == "HIGH_RISK_VOLATILE":
            # Uniswap fees go up due to trading volume, but risk is higher
            base_yields["UNISWAP_ETH_USDC"] *= 1.5
            base_yields["AAVE_STABLECOIN"] *= 1.2 # Demand for stables
        elif regime == "STABLE_GROWTH":
            base_yields["UNISWAP_ETH_USDC"] *= 0.8 # Less trading volume
            base_yields["LIDO_STAKED_ETH"] += 0.5 # Staking is safer
            
        return base_yields

    def get_network_health(self):
        """
        Simulate Network Fundamentals: Stake (PoS security) and Congestion (Gas).
        """
        return {
            "consensus_layer": {
                "mechanism": "Proof of Stake (PoS)",
                "security_status": "HIGH",
                "total_staked_eth": "32.5M ETH", # Mock fundamental data
                "active_validators": 1050000
            },
            "execution_layer": {
                "congestion": "MODERATE",
                "avg_block_time": "12.1s",
                "mempool_backlog": "Low"
            }
        }

    def get_analysis(self):
        df = self.fetch_historical_data()
        if df is None:
            return {"error": "Failed to fetch historical data"}
        
        indicators = self.calculate_indicators(df)
        prediction = self.predict_price_movement(df)
        regime = self.detect_market_regime(df)
        yields = self.predict_yield_stability(df, regime)
        network_health = self.get_network_health()
        
        return {
            "indicators": indicators,
            "ml_prediction": prediction,
            "market_regime": regime,
            "yield_projections": yields,
            "blockchain_fundamentals": network_health
        }
