# Chapter 9 Code Examples: Agent-to-Agent (A2A) Protocol

This directory contains practical code examples demonstrating the A2A Protocol concepts covered in Chapter 9. The runnable ADK integration targets Google ADK 2.6.3 and A2A SDK 1.x with `use_legacy=False`.

## Examples Structure

### Basic A2A Implementation
- `basic_a2a_agent.py` - Exposing a real ADK agent with `to_a2a()`
- `remote_a2a_consumer.py` - Composing current `RemoteA2aAgent` nodes through a Runner
- `agent_card_example.py` - Agent card creation and validation

### Production Deployment
- `docker/` - Docker containerization examples
- `kubernetes/` - Kubernetes deployment manifests
- `security/` - JWT authentication and TLS setup

### Advanced Patterns
- `monitoring/` - Observability and metrics collection
- `resilience/` - Circuit breaker and failover patterns
- `enterprise/` - Multi-agent system examples

### Utilities
- `troubleshooting/` - Diagnostic and debugging tools
- `testing/` - A2A testing utilities

## Running the Examples

Each example includes:
- Requirements file for dependencies
- Setup instructions
- Usage examples
- Configuration options

See individual README files in each subdirectory for specific instructions.

The ADK A2A adapter remains experimental even though the A2A protocol and SDK
are not. Pin and test ADK upgrades, use persistent task storage in production,
and provide authentication headers per invocation rather than embedding
credentials in agent cards or source files.

The JWT file is an in-process teaching simulation. Production services should
prefer asymmetric signing, validate issuer, audience, expiry, and key rotation,
and authorize each request at the transport boundary. Never let a client mint
its own trusted token or reuse mutable authentication state across requests.
