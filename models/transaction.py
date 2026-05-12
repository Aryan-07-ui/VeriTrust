from datetime import datetime

class Transaction:
    """Encapsulates individual transaction data."""
    def __init__(self, tx_id, account_id, amount, timestamp=None):
        self.tx_id = tx_id
        self.account_id = account_id
        self.amount = float(amount)
        self.timestamp = timestamp or datetime.now().isoformat()