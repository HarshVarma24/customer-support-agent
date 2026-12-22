from app.database import SessionLocal
from app.models.order import Order
from app.models.return_policy import ReturnPolicy

def get_order_details(order_id: str):
    """Retrieve order details from the MySQL database."""

    with SessionLocal() as db:
        order = db.query(Order).filter(
            Order.order_id == order_id.strip().upper()
        ).first()

        if order is None:
            return {"error": "Order not found"}

        return {
            "order_id": order.order_id,
            "product": order.product,
            "category": order.category,
            "status": order.status,
            "amount": str(order.amount),
            "delivery_date": (
                order.delivery_date.isoformat()
                if order.delivery_date else None
            )
        }
def search_return_policy(category: str):
    """Retrieve the return policy from MySQL."""

    with SessionLocal() as db:
        policy = db.query(ReturnPolicy).filter(
            ReturnPolicy.category == category.strip().lower()
        ).first()

        if policy is None:
            return {"error": "No policy found for this category"}

        return {
            "category": policy.category,
            "return_period": policy.return_period,
            "refund_available": policy.refund_available,
            "conditions": policy.conditions
        }