import json
import re
from tools.read_tools import get_order, get_customer, get_product
from tools.action_tools import escalate, issue_refund, send_reply
from tools.validation import (
    is_damaged_case,
    check_return_window,
    check_refund_eligibility,
    classify_ticket
)
from utils.logger import log_action
import joblib

vectorizer = joblib.load("models/vectorizer.pkl")
model = joblib.load("models/model.pkl")

def load_data():
    with open("data/orders.json") as f:
        orders = json.load(f)
    with open("data/customers.json") as f:
        customers = json.load(f)
    with open("data/products.json") as f:
        products = json.load(f)
    with open("data/tickets.json") as f:
        tickets = json.load(f)
    return orders, customers, products, tickets


def agent_loop(ticket, orders, customers, products):
    steps = []

    state = {
        "done": False,
        "order": None,
        "customer": None,
        "product": None,
        "decision": None,
        "order_id": None,
        "category": None
    }
    body = ticket["body"].lower()

    # STEP: Classification
    rule_category, urgency = classify_ticket(body)

    steps.append({
        "rule_based_category": rule_category,
        "urgency": urgency
    })

    while not state["done"]:
        if state["category"] is None:
            steps.append({"thought": "Classify ticket using ML model"})

            X = vectorizer.transform([body])
            prediction = model.predict(X)[0]
            confidence = max(model.predict_proba(X)[0])

            if confidence < 0.6:
                prediction = rule_category
                steps.append({"fallback": "rule_based_used"})

            state["category"] = prediction

            steps.append({
                "final_category": prediction,
                "confidence": round(confidence, 2)
            })

            continue

        #Extract Order ID
        if not state["order_id"]:
            steps.append({"thought": "Extract order ID from ticket"})

            match = re.search(r"ord-\d+", body, re.IGNORECASE)

            if not match:
                steps.append({"decision": "missing_order_id"})
                state["done"] = True
                log_action(ticket["ticket_id"], steps)
                return send_reply("Please provide your order ID.")

            clean_id = re.sub(r"[^\w\-]", "", match.group().upper())

            if not re.match(r"^ORD-\d+$", clean_id):
                steps.append({"decision": "invalid_order_id_format"})
                state["done"] = True
                log_action(ticket["ticket_id"], steps)
                return send_reply("Invalid order ID format.")

            state["order_id"] = clean_id
            steps.append({"extracted_order_id": clean_id})
            continue

        # Fetch Order
        if not state["order"]:
            steps.append({"thought": "Fetch order details"})
            order = get_order(state["order_id"], orders)
            steps.append({"action": "get_order", "result": order})
            if not order:
                steps.append({"decision": "order_not_found"})
                state["done"] = True
                log_action(ticket["ticket_id"], steps)
                return send_reply("Order not found.")

            state["order"] = order
            continue

        # Fetch Customer
        if not state["customer"]:
            steps.append({"thought": "Fetch customer"})
            customer = get_customer(state["order"]["customer_id"], customers)

            steps.append({"action": "get_customer", "result": customer})
            state["customer"] = customer
            continue

        # Fetch Product
        if not state["product"]:
            steps.append({"thought": "Fetch product"})
            product = get_product(state["order"]["product_id"], products)

            steps.append({"action": "get_product", "result": product})
            state["product"] = product
            continue

        # GENERAL QUERY
        if state["category"] == "general":
            steps.append({"decision": "general_query"})
            state["done"] = True
            log_action(ticket["ticket_id"], steps)
            return send_reply("Hi, how can we assist you further?")

        # DECISION ENGINE
        if not state["decision"]:
            steps.append({"thought": "Deciding action"})
            order = state["order"]
            customer = state["customer"]
            notes = (order.get("notes") or "").lower()
            if order.get("refund_status") == "refunded":
                state["decision"] = "already_refunded"
            elif order["status"] == "processing":
                state["decision"] = "cancel_allowed"
            elif order["status"] == "shipped":
                state["decision"] = "in_transit"
            elif "exception" in notes:
                state["decision"] = "return_allowed"
            elif customer.get("tier") == "vip" and check_return_window(order):
                state["decision"] = "return_allowed"
            elif state["category"] == "defect" or is_damaged_case(body):
                steps.append({"decision": "damaged_item"})
                eligible = check_refund_eligibility(order)
                steps.append({"refund_check": eligible})
                if not eligible:
                    state["decision"] = "deny_refund"
                elif order["amount"] > 200:
                    state["decision"] = "escalate"
                else:
                    state["decision"] = "refund"
            elif check_return_window(order):
                state["decision"] = "return_allowed"
            else:
                state["decision"] = "deny_return"

            continue

        # ACTION ENGINE 
        name = state["customer"]["name"].split()[0]
        if state["decision"] == "refund":
            result = issue_refund(state["order"])
            steps.append({"action": "issue_refund", "result": result})
            reply = f"Hi {name}, your refund has been processed."
        elif state["decision"] == "escalate":
            result = escalate(ticket["ticket_id"], {"order_id": state["order_id"]})
            steps.append({"action": "escalate", "result": result})
            reply = f"Hi {name}, your case has been escalated."
        elif state["decision"] == "return_allowed":
            reply = f"Hi {name}, your order is eligible for return."
        elif state["decision"] == "deny_return":
            reply = f"Hi {name}, the return window has expired."
        elif state["decision"] == "deny_refund":
            reply = "This order is not eligible for a refund."
        elif state["decision"] == "already_refunded":
            reply = f"Hi {name}, this order has already been refunded."
        elif state["decision"] == "cancel_allowed":
            reply = f"Hi {name}, your order can be cancelled."
        elif state["decision"] == "in_transit":
            reply = f"Hi {name}, your order is in transit."
        else:
            reply = "We are reviewing your request."
        steps.append({"final_decision": state["decision"]})
        state["done"] = True
        log_action(ticket["ticket_id"], steps)
        return send_reply(reply)

    return None


if __name__ == "__main__":
    orders, customers, products, tickets = load_data()

    for ticket in tickets:
        print(f"\nProcessing {ticket['ticket_id']}...\n")
        result = agent_loop(ticket, orders, customers, products)
        print(result)