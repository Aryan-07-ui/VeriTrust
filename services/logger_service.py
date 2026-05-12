import logging

# Configure the logger to write to fraud_alerts.log
logging.basicConfig(
    filename='fraud_alerts.log',
    level=logging.INFO,
    format='%(asctime)s - FRAUD ALERT - %(message)s'
)

class LoggerService:
    @staticmethod
    def log_fraud(tx_id, amount, z_score):
        logging.info(f"TXN: {tx_id}, Amount: ${amount:.2f}, Z-Score: {z_score:.2f}")