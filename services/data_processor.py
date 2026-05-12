import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from models.fraud_detector import FraudDetector
from services.logger_service import LoggerService

class DataProcessor:
    def __init__(self):
        self.df = pd.DataFrame()
        self.mean = 0
        self.std = 1

    def reset(self):
        self.df = pd.DataFrame()

    def load_from_dataframe(self, df):
        self.df = df
        self._analyze()

    def load_demo_data(self):
        np.random.seed(42)
        self.df = pd.DataFrame({
            'tx_id': [f"TXN{i:04d}" for i in range(1, 1001)],
            'account_id': np.random.randint(100, 200, 1000),
            'amount': np.random.exponential(scale=500, size=1000)
        })
        self.df.loc[990:999, 'amount'] = np.random.uniform(10000, 50000, 10)
        self._analyze()

    def _analyze(self, amount_limit=10000, z_limit=3):
        if self.df.empty: return
        
        # 1. Stats (Z-Score)
        self.mean = self.df['amount'].mean()
        self.std = self.df['amount'].std()
        self.df['z_score'] = (self.df['amount'] - self.mean) / self.std
        
        # 2. AI (Isolation Forest)
        model = IsolationForest(contamination=0.01, random_state=42)
        self.df['ml_score'] = model.fit_predict(self.df[['amount']])
        
        # 3. Flagging logic
        self.df['is_fraud'] = (self.df['amount'] > amount_limit) | \
                             (self.df['z_score'] > z_limit) | \
                             (self.df['ml_score'] == -1)
        
        fraud_cases = self.df[self.df['is_fraud']]
        for _, row in fraud_cases.iterrows():
            LoggerService.log_fraud(row['tx_id'], row['amount'], row['z_score'])

    def get_metrics(self):
        if self.df.empty: return {"is_empty": True}
        total = len(self.df)
        flagged = int(self.df['is_fraud'].sum())
        return {
            "is_empty": False,
            "total_transactions": total,
            "flagged_count": flagged,
            "risk_ratio": round((flagged / total * 100), 2),
            "recent_logs": self.df.tail(15).to_dict('records')
        }

    def check_live_transaction(self, tx, amount_limit=10000, z_limit=3):
        if self.df.empty: return {"error": "No data", "is_error": True}
        z_score = (tx.amount - self.mean) / self.std
        is_fraud = (tx.amount > amount_limit) or (z_score > z_limit)
        return {
            "tx_id": tx.tx_id, "amount": float(tx.amount),
            "z_score": float(round(z_score, 2)), "is_fraud": bool(is_fraud)
        }