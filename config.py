# Writes to log.txt file and prints to console for real-time visibility
def log(message):
    with open("log.txt", "a") as f:
        f.write(message + "\n")
    print(message)

# Represents two network paths, simulating two reliable endpoints
NETWORK_PATHS = {
    "primary": "https://www.google.com",
    "backup": "https://www.cloudflare.com"
}

# Demo mode flag to enable failure simulation and phase-based behavior
DEMO_MODE = True