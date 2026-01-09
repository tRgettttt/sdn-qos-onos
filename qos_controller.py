import requests
from requests.auth import HTTPBasicAuth

ONOS = "http://localhost:8181/onos/v1/flows"
AUTH = HTTPBasicAuth("onos", "rocks")
HEADERS = {"Content-Type": "application/json"}

def add_flow(device, in_port, out_port, dscp=None, priority=50000):
    criteria = [
        {"type": "IN_PORT", "port": str(in_port)},
        {"type": "ETH_TYPE", "ethType": "0x0800"}
    ]

    if dscp is not None:
        criteria.append({
            "type": "IP_DSCP",
            "ipDscp": dscp
        })

    flow = {
        "priority": priority,
        "timeout": 0,
        "isPermanent": True,
        "treatment": {
            "instructions": [
                {"type": "OUTPUT", "port": str(out_port)}
            ]
        },
        "selector": {
            "criteria": criteria
        }
    }

    r = requests.post(
        f"{ONOS}/{device}",
        auth=AUTH,
        headers=HEADERS,
        json=flow
    )

    print(f"[FLOW] {device} {in_port}->{out_port} DSCP={dscp} status={r.status_code}")

# =====================================================
# FAST PATH (VoIP, DSCP=46) h1 -> h3
# =====================================================
add_flow("of:0000000000000001", 3, 2, dscp=46)  # s1 → s3
add_flow("of:0000000000000003", 1, 2, dscp=46)  # s3 → s2
add_flow("of:0000000000000002", 2, 3, dscp=46)  # s2 → h3

# FAST PATH (VoIP) h3 -> h1 (REVERSE)
add_flow("of:0000000000000002", 3, 2, dscp=46)  # s2 → s3
add_flow("of:0000000000000003", 2, 1, dscp=46)  # s3 → s1
add_flow("of:0000000000000001", 2, 3, dscp=46)  # s1 → h1

# =====================================================
# SLOW PATH (обычный трафик) h1 -> h3
# =====================================================
add_flow("of:0000000000000001", 3, 1)  # s1 → s2
add_flow("of:0000000000000002", 1, 3)  # s2 → h3

# SLOW PATH (обычный) h3 -> h1 (REVERSE)
add_flow("of:0000000000000002", 3, 1)  # s2 → s1
add_flow("of:0000000000000001", 1, 3)  # s1 → h1

def add_arp(device):
    flow = {
        "priority": 60000,
        "timeout": 0,
        "isPermanent": True,
        "treatment": {
            "instructions": [
                {
                    "type": "OUTPUT",
                    "port": "FLOOD"
                }
            ]
        },
        "selector": {
            "criteria": [
                {
                    "type": "ETH_TYPE",
                    "ethType": "0x0806"
                }
            ]
        }
    }

    r = requests.post(
        f"{ONOS}/{device}",
        auth=AUTH,
        headers=HEADERS,
        json=flow
    )

    print(f"[ARP] {device} status={r.status_code}")


# === Добавляем ARP flood на ВСЕ свичи ===
add_arp("of:0000000000000001")
add_arp("of:0000000000000002")
add_arp("of:0000000000000003")
