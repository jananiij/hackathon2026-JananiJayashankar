from datetime import datetime

def check_return_window(order):
    if not order.get("return_deadline"):
        return False
    deadline = datetime.strptime(order["return_deadline"], "%Y-%m-%d")
    today = datetime.now()
    return today.date() <= deadline.date()

def is_damaged_case(ticket_body):
    keywords = [
        "damaged", "broken", "cracked", "defect",
        "faulty", "not working", "issue"
    ]
    return any(word in ticket_body.lower() for word in keywords)

def check_refund_eligibility(order):
    if order.get("refund_status") == "refunded":
        return False
    if order.get("status") != "delivered":
        return False
    if not check_return_window(order):
        return False
    return True

def classify_ticket(ticket_body):
    body = ticket_body.lower()
    if "cancel" in body:
        category = "cancellation"
    elif "refund" in body:
        category = "refund"
    elif any(word in body for word in ["broken", "damaged", "defect", "faulty"]):
        category = "defect"
    elif "where is my order" in body or "tracking" in body:
        category = "order_status"
    else:
        category = "general"
    if any(word in body for word in ["urgent", "immediately", "asap", "now"]):
        urgency = "high"
    else:
        urgency = "medium"

    return category, urgency