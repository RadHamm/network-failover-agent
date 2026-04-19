# Autonomous Network Failover Agent

## Overview

This project is a simulated **network failover system** that monitors connection health and automatically switches to a backup path when degradation or failure is detected.

It demonstrates:
- TCP socket programming
- HTTP-based latency monitoring
- Statistical anomaly detection
- Autonomous decision-making

---

## How It Works

The system continuously monitors two network paths:

- **Primary** → https://www.google.com  
- **Backup** → https://www.cloudflare.com  

These act as stand-ins for real network connections (e.g., ISP A vs ISP B).

Every few seconds, the system:
1. Measures HTTP latency (application layer)
2. Tests TCP connectivity (transport layer)
3. Detects anomalies using statistical analysis
4. Decides whether to switch paths

---

## Failover Logic

The agent switches from primary → backup when:

- 2 consecutive failures occur  
**OR**
- 3 consecutive anomalies are detected  

It switches back when:

- Primary is stable again
- No anomalies are present
- TCP connectivity is restored

---

## Demo Behavior

A built-in simulator cycles through:

- HEALTHY
- DEGRADED
- FAILED
- RECOVERING

This ensures:
- Failures are visible
- Recovery is demonstrated
- The full failover cycle can be observed

---

## Setup Instructions

### 1. Install dependencies

pip install requests

### 2. Run the program

python main.py


## Output

The console will display:

Active path (PRIMARY / BACKUP)
Latency and health score
TCP connectivity status
Anomaly detection results
Decision reasoning

## Project Structure
main.py        → Orchestrates monitoring and decisions  
monitor.py     → Handles network checks and anomaly detection  
failover.py    → Decision-making logic  
config.py      → Configuration and logging  