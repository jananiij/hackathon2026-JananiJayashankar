import json
from datetime import datetime

def log_action(ticet_id, steps):
    log={
        "ticket_id" : ticet_id,
        "timestamp": str(datetime.now()),
        "steps": steps 
    }
    with open ("audit_log.json" , "a") as f:
        f.write(json.dumps(log, indent=2) + "\n")