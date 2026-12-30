from app.database import SessionLocal
from app.models.order import Order
from app.models.return_policy import ReturnPolicy
from datetime import date
from app.models.refund_request import RefundRequest
from sqlalchemy.sql import func
from typing import Optional
from sqlalchemy.exc import IntegrityError
from app.models.ticket import Ticket
import re
from app.schemas.ticket import TicketCategory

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

def check_refund_eligibility(order_id: str):
    """Check preliminary refund eligibility for an order."""

    order = get_order_details(order_id)

    if "error" in order:
        return order
    
    if order["status"] != "delivered":
        return{
            "eligible": False,
            "reason": "Order has not been delivered. Manual review required."
        }

    policy = search_return_policy(order["category"])

    if "error" in policy:
        return policy

    if not policy["refund_available"]:
        return{
            "eligible": False,
            "reason": "Refund is not permitted under the return policy."
        }

    if not order["delivery_date"]:
        return{
            "eligible": None,
            "reason": "Delivery date is unavailable."
        }
    
    delivery_date = date.fromisoformat(order["delivery_date"])

    days_since_delivery = (date.today() - delivery_date).days

    if days_since_delivery < 0:
        return {
            "eligible": None,
            "reason": "Invalid delivery date. Manual review required."
        }
    
    if days_since_delivery > policy["return_period"]:
        return {
            "eligible": False,
            "reason": "Order return window has expired."
        }

    return {
        "eligible": True,
        "order_id": order["order_id"],
        "days_since_delivery": days_since_delivery,
        "return_period": policy["return_period"],
        "conditions": policy["conditions"],
        "approval_required": True
    }

def create_refund_request(
    order_id: str,
    thread_id: str,
    operation_id: str,
    reason: Optional[str] = None
):
    with SessionLocal() as db:

        existing = db.query(RefundRequest).filter(
            RefundRequest.operation_id == operation_id
        ).first()

        if existing:
            return {
                "refund_id": existing.id,
                "status": existing.status
            }

        refund = RefundRequest(
            order_id=order_id,
            thread_id=thread_id,
            operation_id=operation_id,
            reason=reason,
            status="pending"
        )

        db.add(refund)

        try:
            db.commit()
        except IntegrityError:
            db.rollback()

            refund = db.query(RefundRequest).filter(
                RefundRequest.operation_id == operation_id
            ).first()

            if refund is None:
                raise

        db.refresh(refund)

        return {
            "refund_id": refund.id,
            "status": refund.status
        }
        
def update_refund_status(refund_id: int, approved: bool):

    with SessionLocal() as db:

        refund = db.query(RefundRequest).filter(
            RefundRequest.id == refund_id
        ).with_for_update().first()

        if refund is None:
            return {"error": "Refund request not found"}

        if refund.status != "pending":
            return {
                "refund_id": refund.id,
                "status": refund.status,
                "message": "Request already reviewed"
            }

        refund.status = "approved" if approved else "rejected"
        refund.reviewed_at = func.now()

        db.commit()
        db.refresh(refund)

        return {
            "refund_id": refund.id,
            "order_id": refund.order_id,
            "status": refund.status
        }

def create_support_ticket(
    customer_name: str,
    customer_email: str,
    subject: str,
    description: str,
    category: str = "general",
    order_id: Optional[str] = None,
    operation_id: Optional[str] = None
):
    customer_name = customer_name.strip()
    customer_email = customer_email.strip()
    subject = subject.strip()
    description = description.strip()
    category = category.strip().lower()

    if not customer_name:
        return {"error": "Customer name is required"}

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", customer_email):
        return {"error": "Invalid email address"}

    if not subject:
        return {"error": "Subject is required"}

    if not description:
        return {"error": "Description is required"}

    valid_categories = {item.value for item in TicketCategory}

    if category not in valid_categories:
        return {"error": "Invalid ticket category"}

    with SessionLocal() as db:

        if operation_id is not None:
            existing = db.query(Ticket).filter(
                Ticket.operation_id == operation_id
            ).first()

            if existing:
                return {
                    "ticket_id": existing.id,
                    "order_id": existing.order_id,
                    "status": existing.status
                }

        if order_id is not None:
            order_id = order_id.strip().upper()

            order = db.query(Order).filter(
                Order.order_id == order_id
            ).first()

            if order is None:
                return {"error": "Order not found"}

        ticket = Ticket(
            customer_name=customer_name,
            customer_email=customer_email,
            subject=subject,
            description=description,
            category=category,
            order_id=order_id,
            operation_id=operation_id,
            status="open"
        )

        db.add(ticket)

        try:
            db.commit()

        except IntegrityError:
            db.rollback()

            if operation_id is None:
                raise

            ticket = db.query(Ticket).filter(
                Ticket.operation_id == operation_id
            ).first()

            if ticket is None:
                raise

        db.refresh(ticket)

        return {
            "ticket_id": ticket.id,
            "order_id": ticket.order_id,
            "subject": ticket.subject,
            "category": ticket.category,
            "status": ticket.status
        }