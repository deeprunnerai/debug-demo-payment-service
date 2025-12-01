from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional
import logging

from app.database import get_db, engine
from app.models import Base, Payment
from app.payment_service import PaymentService
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Payment Processing Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

payment_service = PaymentService()


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/api/v1/payments")
async def create_payment(
    amount: int,
    currency: str,
    customer_id: str,
    description: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Create a new payment transaction
    Amount should be in cents (e.g., 1000 = $10.00)
    """
    try:
        logger.info(f"Creating payment for customer {customer_id}, amount: {amount} {currency}")

        result = payment_service.create_charge(
            amount=amount,
            currency=currency,
            customer_id=customer_id,
            description=description
        )

        payment = Payment(
            stripe_payment_id=result["id"],
            amount=amount,
            currency=currency,
            customer_id=customer_id,
            status=result["status"],
            description=description
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)

        logger.info(f"Payment created successfully: {payment.id}")

        return {
            "payment_id": payment.id,
            "stripe_payment_id": payment.stripe_payment_id,
            "amount": payment.amount,
            "currency": payment.currency,
            "status": payment.status
        }

    except Exception as e:
        logger.error(f"Payment creation failed: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/payments/{payment_id}")
async def get_payment(payment_id: int, db: Session = Depends(get_db)):
    """Get payment details by ID"""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()

    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    return {
        "payment_id": payment.id,
        "stripe_payment_id": payment.stripe_payment_id,
        "amount": payment.amount,
        "currency": payment.currency,
        "customer_id": payment.customer_id,
        "status": payment.status,
        "created_at": payment.created_at
    }


@app.post("/api/v1/payments/{payment_id}/refund")
async def refund_payment(payment_id: int, db: Session = Depends(get_db)):
    """Refund a payment"""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()

    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    if payment.status == "refunded":
        raise HTTPException(status_code=400, detail="Payment already refunded")

    try:
        refund_result = payment_service.refund_charge(payment.stripe_payment_id)

        payment.status = "refunded"
        db.commit()

        return {
            "payment_id": payment.id,
            "status": payment.status,
            "refund_id": refund_result["id"]
        }

    except Exception as e:
        logger.error(f"Refund failed: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/payments")
async def list_payments(
    customer_id: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all payments, optionally filtered by customer"""
    query = db.query(Payment)

    if customer_id:
        query = query.filter(Payment.customer_id == customer_id)

    payments = query.limit(limit).all()

    return {
        "payments": [
            {
                "payment_id": p.id,
                "amount": p.amount,
                "currency": p.currency,
                "customer_id": p.customer_id,
                "status": p.status,
                "created_at": p.created_at
            }
            for p in payments
        ],
        "count": len(payments)
    }


@app.post("/api/v1/webhooks/stripe")
async def stripe_webhook(request: dict, stripe_signature: Optional[str] = Header(None)):
    """Handle Stripe webhook events"""
    event_type = request.get("type")

    logger.info(f"Received webhook event: {event_type}")

    if event_type == "payment_intent.succeeded":
        payment_intent = request.get("data", {}).get("object", {})
        logger.info(f"Payment succeeded: {payment_intent.get('id')}")

    return {"status": "received"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
