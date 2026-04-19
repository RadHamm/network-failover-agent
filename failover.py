class NetworkFailoverAgent:
    # """
    # Intelligent network failover agent with statistical anomaly detection.
    # Makes informed failover decisions based on degradation patterns,
    # combining rule-based thresholds with statistical analysis.
    # """
    def __init__(self):
        self.active_path = "primary"

        self.primary_fail_count = 0
        self.backup_fail_count = 0

        self.last_latency = 0
        self.last_score = 0
        
        # AI decision state
        self.primary_anomaly_streak = 0
        self.backup_anomaly_streak = 0
        self.last_decision_reason = "Initialization"

    def evaluate(self, primary_latency, primary_score, backup_latency, backup_score, 
                 primary_is_anomaly=False, backup_is_anomaly=False, 
                 primary_tcp_ok=True, backup_tcp_ok=True):
        # """
        # Intelligent failover evaluation combining multiple health indicators:
        # - HTTP latency and scores (rule-based thresholds)
        # - Statistical anomaly detection (Z-score analysis)
        # - TCP connectivity (socket-level health)
        # """
        
        # Track anomaly streaks (sustained degradation)
        if primary_is_anomaly or primary_latency is None:
            self.primary_anomaly_streak += 1
        else:
            self.primary_anomaly_streak = 0
            
        if backup_is_anomaly or backup_latency is None:
            self.backup_anomaly_streak += 1
        else:
            self.backup_anomaly_streak = 0

        # Primary Tracking (with anomaly intelligence)
        if primary_latency is None or primary_score < 40 or not primary_tcp_ok:
            self.primary_fail_count += 1
        else:
            self.primary_fail_count = 0
            
        # Backup Tracking
        if backup_latency is None or backup_score < 40 or not backup_tcp_ok:
            self.backup_fail_count += 1
        else:
            self.backup_fail_count = 0

        # AI-Driven Failover Logic
        if self.active_path == "primary":
            # Failover threshold: 2 hard failures OR 3 sustained anomalies
            if self.primary_fail_count >= 2 or self.primary_anomaly_streak >= 3:
                if self.primary_fail_count >= 2:
                    self.last_decision_reason = f"Hard failure (count: {self.primary_fail_count})"
                else:
                    self.last_decision_reason = f"Sustained degradation (anomalies: {self.primary_anomaly_streak})"
                print(f"Primary Degraded -> Switching to backup ({self.last_decision_reason})")
                self.active_path = "backup"

        # Failback Condition: Primary recovered AND backup looks good
        elif self.active_path == "backup":
            if (self.primary_fail_count == 0 and primary_score > 70 and 
                self.primary_anomaly_streak == 0 and primary_tcp_ok):
                self.last_decision_reason = "Primary recovered"
                print(f"Primary recovered -> Switching back to primary ({self.last_decision_reason})")
                self.active_path = "primary"

        # Display State
        if self.active_path == "primary":
            self.last_latency = primary_latency
            self.last_score = primary_score
        else:
            self.last_latency = backup_latency
            self.last_score = backup_score
        
    def get_active_status(self):
        return {
            "active_path": self.active_path,
            "latency": self.last_latency,
            "health_score": self.last_score,
            "decision_reason": self.last_decision_reason
        }