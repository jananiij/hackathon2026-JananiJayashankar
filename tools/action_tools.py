from datetime import datetime

def send_reply(message):
    return {
        "status": "reply_sent",
        "message": message
    }

def issue_refund(order):
    if order.get("refund_status") == "refunded":
        return {"status": "already_refunded"}
    order["refund_status"] = "refunded"
    return {
        "status": "refund_issued",
        "amount": order["amount"]
    }

def escalate(ticket_id, reason):
    return {
        "status": "escalated",
        "ticket_id": ticket_id,
        "reason": reason,
        "timestamp": str(datetime.now())
    }