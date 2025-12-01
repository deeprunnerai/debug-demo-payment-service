# Payment Service - Production Readiness Assessment

## Your Mission

You've been asked to review and fix a payment processing service before it goes to production. The service integrates with Stripe to handle payment transactions, but the previous developer left several critical issues unresolved.

## Background

This FastAPI service is designed to:
- Process payment charges through Stripe
- Store payment records in a database
- Handle refunds
- Receive webhook notifications from Stripe
- Provide payment history for customers

The service currently "works" in basic testing, but there are concerns about production readiness, particularly around:
- Security
- Performance under load
- Data integrity
- Reliability

## Your Goals

### Primary Objectives

1. **Get the service running**
   - Fix any configuration issues preventing startup
   - Ensure basic payment operations work correctly

2. **Identify and fix critical bugs**
   - Look for issues that could cause data corruption
   - Find problems that could affect reliability
   - Address any security vulnerabilities

3. **Ensure production readiness**
   - Consider what happens under concurrent load
   - Think about edge cases (retries, failures, race conditions)
   - Evaluate the service from a systems design perspective

### What We're Looking For

We want to see how you:
- Approach debugging systematically
- Read and understand existing code
- Identify both obvious and subtle issues
- Think about production concerns
- Communicate your findings and reasoning

## Areas to Investigate

Consider these questions as you explore:

**Configuration & Setup**
- Are all environment variables configured correctly?
- Will the service start and connect to its dependencies?

**Security**
- Are there any security vulnerabilities in payment handling?
- How does the service verify external requests?
- Are secrets managed properly?

**Data Integrity**
- What happens if a request is retried?
- Could concurrent requests cause issues?
- Is the data model appropriate for a payment system?

**Performance & Scalability**
- How will this service handle 100 concurrent requests?
- Are database queries optimized?
- Are there any bottlenecks?

**Error Handling**
- What happens when Stripe API calls fail?
- Are errors logged appropriately?
- Will users get meaningful error messages?

**Best Practices**
- What's missing that a production payment system needs?
- How could this code be improved?
- What monitoring or observability should be added?

## Deliverables

By the end of this exercise, you should be able to:

1. **Demonstrate fixes** for the issues you found
2. **Explain the problems** and why they matter
3. **Discuss improvements** for production deployment
4. **Walk through your debugging process** and reasoning

## Resources

- **API Documentation**: Visit `http://localhost:8000/docs` when running
- **Logs**: Check the `logs/` directory for error messages and clues
- **Tests**: Run `pytest tests/ -v` to see what's passing/failing
- **Stripe Docs**: https://stripe.com/docs/api (for reference)

## Time Expectation

This assessment is designed for **60 minutes**. Focus on:
- First 15 mins: Getting the service running and understanding the code
- Next 30 mins: Finding and fixing issues
- Final 15 mins: Discussing improvements and trade-offs

Don't worry if you don't find everything - we're more interested in your approach and thinking than in finding every single issue.

## Getting Started

1. Review the README.md for setup instructions
2. Get the service running
3. Try making some API calls
4. Read through the code
5. Check the logs
6. Start fixing what you find

Good luck! Remember to think out loud and explain your reasoning as you work.
