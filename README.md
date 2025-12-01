# Payment Processing Service - Debugging Exercise

## Context

You've inherited a FastAPI-based payment processing service that integrates with Stripe. The service was working in development but has several issues that need to be addressed before it can be deployed to production.

The service handles:
- Creating payment charges via Stripe
- Retrieving payment information
- Processing refunds
- Listing payments by customer
- Receiving Stripe webhook events

## Setup

1. **Clone and navigate to the project**
   ```bash
   cd debug-demo-payment-service
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   ```

   Then edit `.env` and add your Stripe test API key:
   - Get a test key from: https://dashboard.stripe.com/test/apikeys
   - Or use this test key for the exercise: `sk_test_51234567890abcdef`

5. **Run the application**
   ```bash
   python -m uvicorn app.main:app --reload
   ```

6. **Run tests**
   ```bash
   pytest tests/ -v
   ```

## Your Task

The application has several bugs and design issues that need to be identified and fixed. Your goal is to:

1. **Get the application running properly** - Fix any startup or configuration issues
2. **Identify and fix bugs** - Both obvious and hidden bugs
3. **Address design and architecture issues** - Particularly important for a production payment system
4. **Ensure the core functionality works** - Payments can be created, retrieved, and refunded

## Testing the API

Once running, you can test the API at `http://localhost:8000`:

### Create a Payment
```bash
curl -X POST http://localhost:8000/api/v1/payments \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 1000,
    "currency": "usd",
    "customer_id": "cus_test123",
    "description": "Test payment"
  }'
```

### Get Payment Details
```bash
curl http://localhost:8000/api/v1/payments/1
```

### List Payments
```bash
curl http://localhost:8000/api/v1/payments?customer_id=cus_test123
```

### Refund a Payment
```bash
curl -X POST http://localhost:8000/api/v1/payments/1/refund
```

### API Documentation
Visit `http://localhost:8000/docs` for interactive API documentation.

## What to Look For

Consider the following areas as you debug:

- **Configuration issues** - Are environment variables set up correctly?
- **Integration bugs** - Is the Stripe integration working properly?
- **Performance issues** - Will this scale under load?
- **Security concerns** - Are there vulnerabilities in the payment flow?
- **Data integrity** - Could race conditions cause problems?
- **Best practices** - What's missing for a production payment system?

## Time Limit

You have **60 minutes** to complete this exercise.

## Evaluation Criteria

You will be evaluated on:

- **Bug identification** - Can you find both obvious and subtle issues?
- **Debugging methodology** - How systematic is your approach?
- **Code comprehension** - Do you understand the payment flow?
- **Problem-solving** - Can you explain your reasoning?
- **Communication** - Can you articulate the issues and fixes?
- **Best practices** - Do you know what a production payment system needs?

## Tips

- Read error messages carefully
- Check the logs in `logs/` directory
- Use the test suite to validate your fixes
- Think about what could go wrong in production
- Consider security, performance, and data integrity

Good luck!
