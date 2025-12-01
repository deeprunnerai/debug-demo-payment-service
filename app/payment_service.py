import stripe
import logging
from typing import Dict, Any
from app.config import settings

logger = logging.getLogger(__name__)


class PaymentService:
    def __init__(self):
        stripe.api_key = settings.STRIPE_API_KEY

    def create_charge(
        self,
        amount: int,
        currency: str,
        customer_id: str,
        description: str = None
    ) -> Dict[str, Any]:
        """Create a payment charge via Stripe"""
        logger.info(f"Creating Stripe charge: {amount} {currency} for {customer_id}")

        payment_intent = stripe.PaymentIntent.create(
            amount=amount,
            currency=currency,
            customer=customer_id,
            description=description,
            confirm=True,
            payment_method="pm_card_visa"
        )

        return {
            "id": payment_intent.id,
            "status": payment_intent.status,
            "amount": payment_intent.amount,
            "currency": payment_intent.currency
        }

    def refund_charge(self, payment_intent_id: str) -> Dict[str, Any]:
        """Refund a charge via Stripe"""
        logger.info(f"Refunding payment: {payment_intent_id}")

        refund = stripe.Refund.create(
            payment_intent=payment_intent_id
        )

        return {
            "id": refund.id,
            "status": refund.status,
            "amount": refund.amount
        }

    def get_payment_status(self, payment_intent_id: str) -> str:
        """Get current status of a payment from Stripe"""
        payment_intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        return payment_intent.status

    def list_customer_payments(self, customer_id: str, limit: int = 10) -> list:
        """List all payments for a customer"""
        payment_intents = stripe.PaymentIntent.list(
            customer=customer_id,
            limit=limit
        )

        return [
            {
                "id": pi.id,
                "amount": pi.amount,
                "currency": pi.currency,
                "status": pi.status,
                "created": pi.created
            }
            for pi in payment_intents.data
        ]
