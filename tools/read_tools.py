import random
import time

def simulate_failure():
    if random.random() < 0.1:
        raise Exception("Tool timeout / failure")

def with_retry(func, *args, retries=2):
    for attempt in range(retries + 1):
        try:
            simulate_failure()
            return func(*args)
        except Exception as e:
            if attempt == retries:
                raise e
            time.sleep(0.1)  

def _get_order(order_id, orders):
    for order in orders:
        if order["order_id"] == order_id:
            return order
    return None

def get_order(order_id, orders):
    return with_retry(_get_order, order_id, orders)

def _get_customer(customer_id, customers):
    for customer in customers:
        if customer["customer_id"] == customer_id:
            return customer
    return None

def get_customer(customer_id, customers):
    return with_retry(_get_customer, customer_id, customers)

def _get_product(product_id, products):
    for product in products:
        if product["product_id"] == product_id:
            return product
    return None

def get_product(product_id, products):
    return with_retry(_get_product, product_id, products)