def get_order_details(order_id: str):
    """
    Retrieve order details using the order ID.
    """

    # Temporary mock data
    orders = {
        "ORD101": {
            "order_id": "ORD101",
            "product": "Wireless Headphones",
            "status": "shipped",
            "amount": 2499,
            "delivery_date": "2026-11-10"
        },
        "ORD102": {
            "order_id": "ORD102",
            "product": "Laptop",
            "status": "delivered",
            "amount": 65000,
            "delivery_date": "2026-11-05"
        }
    }

    return orders.get(order_id, {
        "error": "Order not found"
    })