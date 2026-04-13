import sqlite3
import os
from datetime import datetime

class DeFiLogger:
    def __init__(self, db_path="defi_agent.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                coin_id TEXT,
                price REAL,
                change_24h REAL,
                gas_price_gwei REAL,
                analysis TEXT,
                risk_evaluation TEXT,
                status TEXT
            )
        ''')
        conn.commit()
        conn.close()

    def log_decision(self, state):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        market_data = state.get("market_data", {})
        
        cursor.execute('''
            INSERT INTO logs (coin_id, price, change_24h, gas_price_gwei, analysis, risk_evaluation, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            state.get("coin_id"),
            market_data.get("price"),
            market_data.get("change_24h"),
            market_data.get("gas_price_gwei"),
            state.get("analysis"),
            state.get("risk_evaluation"),
            state.get("status")
        ))
        
        conn.commit()
        conn.close()

    def get_recent_logs(self, limit=5):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM logs ORDER BY timestamp DESC LIMIT ?', (limit,))
        logs = cursor.fetchall()
        conn.close()
        return logs
