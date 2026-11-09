def get_order_details(order_id: str):
    """
    Retrieve order details using the order ID.
    """

    # Temporary mock data
    orders = {
        "ORD101": {
            "order_id": "ORD101",
            "product": "Wireless Headphones",
            "category": "electronics",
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

def search_return_policy(category: str):
    """
    Retrieve return policy based on product category.
    """

    policies = {
        "electronics": {
            "return_period": 7,
            "refund_available": True,
            "conditions": "Product must be unused and in original packaging."
        },
        "clothing": {
            "return_period": 15,
            "refund_available": True,
            "conditions": "Tags must be attached and product must be unused."
        },
        "general": {
            "return_period": 10,
            "refund_available": True,
            "conditions": "Product must be in its original condition."
        }
    }

    return policies.get(category.lower(),{
        "error": "No policy found for this category."
    })