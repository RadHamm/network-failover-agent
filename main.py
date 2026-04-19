import time
from monitor import (FailureSimulator, apply_phase, ping_host, get_health_score, 
                     check_http_latency, simulate_failure, check_tcp_connection, AnomalyDetector)
from failover import NetworkFailoverAgent
from config import log
from config import NETWORK_PATHS
from urllib.parse import urlparse

failover_agent = NetworkFailoverAgent()
sim = FailureSimulator()

# Initialize anomaly detectors for AI-driven decision making
primary_anomaly_detector = AnomalyDetector(window_size=10, deviation_threshold=2.0)
backup_anomaly_detector = AnomalyDetector(window_size=10, deviation_threshold=2.0)


def extract_host(url):
    # """Extract hostname from URL for TCP checks."""
    parsed = urlparse(url)
    return parsed.hostname or parsed.netloc.split(':')[0]


while True:

    phase = sim.get_phase()

    # Active Path Monitoring

    primary_latency = check_http_latency(NETWORK_PATHS["primary"])
    primary_latency = apply_phase(primary_latency, phase)
    primary_score = get_health_score(primary_latency)
    
    # TCP socket-level health check
    primary_host = extract_host(NETWORK_PATHS["primary"])
    primary_tcp_ok = check_tcp_connection(primary_host) is not None
    
    # Anomaly detection for primary (check BEFORE adding to history)
    primary_is_anomaly, primary_anomaly_conf = primary_anomaly_detector.is_anomaly(primary_latency)
    primary_anomaly_detector.add_latency(primary_latency)

    backup_latency = check_http_latency(NETWORK_PATHS["backup"])
    # Keep backup artificially stable for cleaner demo behavior
    if backup_latency is not None:
        backup_latency = min(backup_latency, 80)  # Clamp to stable range
    backup_score = get_health_score(backup_latency)
    
    # TCP socket-level health check
    backup_host = extract_host(NETWORK_PATHS["backup"])
    backup_tcp_ok = check_tcp_connection(backup_host) is not None
    
    # Anomaly detection for backup (check BEFORE adding to history)
    backup_is_anomaly, backup_anomaly_conf = backup_anomaly_detector.is_anomaly(backup_latency)
    backup_anomaly_detector.add_latency(backup_latency)

    # Agent Decision Making (now with anomaly detection)
    failover_agent.evaluate(
        primary_latency = primary_latency,
        primary_score = primary_score,
        backup_latency = backup_latency,
        backup_score = backup_score,
        primary_is_anomaly = primary_is_anomaly,
        backup_is_anomaly = backup_is_anomaly,
        primary_tcp_ok = primary_tcp_ok,
        backup_tcp_ok = backup_tcp_ok
    )

    status = failover_agent.get_active_status()
    print(f"\n ================= Network Status =================")
    log(f"PHASE        : {phase} ")
    log(f"ACTIVE PATH  : {status['active_path'].upper()}")
    log(f"PRIMARY       : {primary_latency} ms ({primary_score})")
    log(f"BACKUP       : {backup_latency} ms ({backup_score})")
    log(f"HEALTH SCORE : {status['health_score']} / 100 ")
    log(f"TCP OK       : PRIMARY={primary_tcp_ok}, BACKUP={backup_tcp_ok}")
    log(f"ANOMALY      : PRIMARY={primary_is_anomaly} ({primary_anomaly_conf:.2f}), BACKUP={backup_is_anomaly} ({backup_anomaly_conf:.2f})")
    log(f"DECISION     : {status['decision_reason']}")
    print("================================================")

    time.sleep(2)