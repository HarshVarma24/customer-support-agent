from app.services.tools import create_support_ticket

if __name__ == "__main__":

    data = {
        "customer_name": "Test Customer",
        "customer_email": "test@example.com",
        "subject": "Damaged Laptop",
        "description": "Replacement required",
        "category": "damaged_product",
        "order_id": "ORD102"
    }

    print(create_support_ticket(
        **{**data, "customer_email": "invalid_email"}
    ))

    print(create_support_ticket(
        **{**data, "category": "unknown"}
    ))

    print(create_support_ticket(
        **{**data, "subject": ""}
    ))

    print(create_support_ticket(
        **{**data, "order_id": "ORD999"}
    ))