class FraudDetector:
    """Holds the logic constraints for detecting fraud."""
    
    @staticmethod
    def is_fraudulent(amount, z_score, amount_threshold=10000, z_threshold=3):
        """
        Flags transaction if amount > $10k OR Z-Score > 3
        Z-Score = (x - mean) / std
        """
        is_amount_high = amount > amount_threshold
        is_statistically_anomalous = z_score > z_threshold
        
        return is_amount_high or is_statistically_anomalous