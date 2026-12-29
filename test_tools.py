from app.services.tools import create_support_ticket

if __name__ == "__main__":

    result = create_support_ticket(
        customer_name="Test Customer",
        customer_email="test@example.com",
        subject="Damaged laptop received",
        description="Customer received a laptop with a damaged screen.",
        category="damaged_product"
    )

    print(result)
