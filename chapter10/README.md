# Chapter 10 Code Examples: Agent Payment Protocol (AP2)

This directory contains practical code examples demonstrating the Agent Payment Protocol (AP2) concepts covered in Chapter 10.

The files in this chapter are deterministic protocol simulations, not a claim
that AP2 domain classes are Google ADK `Agent` subclasses. To build a live
assistant, expose the validated commerce operations as ADK function tools and
keep payment authorization, credentials, and final execution behind a trusted
server boundary.

## Examples Structure

### Core AP2 Implementation
- `ap2_shopping_agent.py` - Shopping agent with AP2 payment capabilities
- `ap2_merchant_agent.py` - Merchant agent supporting AP2 transactions
- `credential_manager.py` - Verifiable credentials creation and management
- `payment_processor.py` - AP2-compliant payment processing

### Transaction Types
- `human_present_flow.py` - Human-present transaction implementation
- `autonomous_flow.py` - Human-not-present autonomous transactions
- `multi_agent_commerce.py` - A2A + AP2 integration example

### Security and Privacy
- `security_manager.py` - Cryptographic security implementation
- `privacy_manager.py` - Privacy-preserving transaction handling
- `audit_trail.py` - Transaction audit and compliance

### Testing and Development
- `ap2_test_framework.py` - Testing utilities for AP2 implementations
- `mock_payment_network.py` - Mock payment network for testing
- `integration_tests.py` - End-to-end integration tests

### Production Deployment
- `production_manager.py` - Production deployment utilities
- `monitoring.py` - AP2 transaction monitoring
- `performance_optimization.py` - Scalability and performance tools

## Prerequisites

- Python 3.10 or higher
- Google Agent ADK
- AP2 types package
- Cryptography libraries

## Installation

```bash
# Install AP2 types package
pip install git+https://github.com/google-agentic-commerce/AP2.git@main

# Install other dependencies
pip install -r requirements.txt
```

## Running Examples

Each example includes detailed documentation and can be run independently. See individual files for specific usage instructions.

## Key Concepts Demonstrated

- Verifiable Credentials (Intent, Cart, and Payment Mandates)
- Human-present vs human-not-present transaction flows
- Cryptographic signature creation and verification
- Privacy-preserving transaction processing
- Integration with A2A protocol for multi-agent commerce
- Security best practices for agent payments
- Testing and monitoring of AP2 implementations
