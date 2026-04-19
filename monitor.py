import subprocess
import time
import platform
import random
import requests
import socket
from collections import deque
import statistics

# Simulates real-world network conditions in phases.
#  To make demo predictable and repeatable.

class FailureSimulator:

    def __init__(self):
        self.start_time = time.time()

    def get_phase(self):
        elapsed = time.time() - self.start_time

        cycle = elapsed % 40

        if cycle < 10:
            return "HEALTHY"
        elif cycle < 20:
            return "DEGRADED"
        elif cycle < 30:
            return "FAILED"
        else:
            return "RECOVERING"

# Modifies latency based on current phase
def apply_phase(latency, phase):
    if latency is None:
        return None
    if phase == "HEALTHY":
        return latency * random.uniform(0.8, 1.1)
    if phase == "DEGRADED":
        return latency * random.uniform(1.5, 3.0)
    if phase == "FAILED":
        return None
    if phase == "RECOVERING":
        return latency * random.uniform(0.9, 1.3)
    return latency

def ping_host(host="8.8.8.8"):

    param = '-n' if platform.system().lower()=='windows' else '-c'
    command = ['ping', param, '1', host]
    
    try:
        output = subprocess.check_output(command, stderr=subprocess.STDOUT, universal_newlines=True)

        if "time=" in output:
            start = output.find("time=") + 5
            end = output.find("ms", start)
            latency = float(output[start:end])
            return latency
        return None
    except subprocess.CalledProcessError:
        return None
    
def get_health_score(latency):
    if latency is None:
        return 0
    elif latency < 50:
        return 100
    elif latency < 100:
        return 75
    elif latency < 200:
        return 50
    else:
        return 25
    
def simulate_failure(latency, failure_rate = 0.2):

   if random.random() < failure_rate:
       return None
   return latency

# Application-layer health check (HTTP)
# Measures response time and service availability (status code)
def check_http_latency(url):

    try: 
        start = time.time()
        response = requests.get(url, timeout = 2)
        end = time.time()

        latency = (end - start) * 1000

        return latency if response.status_code == 200 else None

    except requests.exceptions.RequestException:
        return None
    
def inject_failure(latency, failure_rate):
    if latency is None:
        return None
    if random.random() < failure_rate:
        return None
    return latency

# Transport-layer health check (TCP)
# Uses raw sockets to test is TCP connection can be established,
# and how long it takes.
def check_tcp_connection(host, port=443, timeout=2):

    try:
        start = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        end = time.time()
        sock.close()
        
        if result == 0:
            latency = (end - start) * 1000
            return latency
        return None
    except socket.error:
        return None

class AnomalyDetector:
#
#     Statistical anomaly detection using Z-score analysis.
#     Distinguishes between temporary latency spikes and actual degradation,
#     inspired by AI-driven observability systems.
#
    def __init__(self, window_size=10, deviation_threshold=2.0):
        self.latency_history = deque(maxlen=window_size)
        self.deviation_threshold = deviation_threshold  # standard deviations
        
    def add_latency(self, latency):
        # """Add a latency measurement to history."""
        if latency is not None:
            self.latency_history.append(latency)
    
    def is_anomaly(self, latency):
        # """
        # Detect if current latency is an anomaly.
        # Returns: (is_anomaly, confidence)
        # """
        if latency is None:
            return True, 1.0  # Connection failure is always an anomaly
        
        if len(self.latency_history) < 3:
            return False, 0.0  # Not enough data
        
        mean = statistics.mean(self.latency_history)
        stdev = statistics.stdev(self.latency_history) if len(self.latency_history) > 1 else 0
        
        if stdev == 0:
            return False, 0.0
        
        z_score = abs((latency - mean) / stdev)
        is_anomaly = z_score > self.deviation_threshold
        confidence = min(z_score / (self.deviation_threshold * 2), 1.0)
        
        return is_anomaly, confidence
    
    def get_baseline(self):
        # """Get current baseline (mean) latency."""
        if len(self.latency_history) == 0:
            return None
        return statistics.mean(self.latency_history)

