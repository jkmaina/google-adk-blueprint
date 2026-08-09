# Chapter 22 Code Examples Setup Guide

This guide helps you set up and run the A2A Protocol code examples from Chapter 22.

## Prerequisites

- Python 3.9 or higher
- Google Agent ADK installed
- Docker (optional, for containerization examples)
- Kubernetes cluster (optional, for K8s examples)

## Installation

1. **Clone the repository and navigate to the examples directory:**
   ```bash
   cd code-examples/chapter22
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Examples

### Basic A2A Examples

1. **Start a basic A2A agent:**
   ```bash
   python basic_a2a_agent.py
   ```
   - Agent will be available at `http://localhost:8080`
   - Agent card at `http://localhost:8080/.well-known/agent-card.json`

2. **Test remote A2A consumption:**
   ```bash
   python remote_a2a_consumer.py
   ```

3. **Create and validate agent cards:**
   ```bash
   python agent_card_example.py
   ```

### Security Examples

1. **JWT Authentication:**
   ```bash
   python security/jwt_auth.py
   ```

### Monitoring Examples

1. **Start monitoring (requires Prometheus):**
   ```bash
   python monitoring/a2a_monitoring.py
   ```
   - Metrics available at `http://localhost:8000`

### Resilience Examples

1. **Circuit breaker patterns:**
   ```bash
   python resilience/circuit_breaker.py
   ```

### Enterprise Examples

1. **Multi-agent system:**
   ```bash
   python enterprise/multi_agent_system.py
   ```

### Troubleshooting Examples

1. **Run diagnostics:**
   ```bash
   python troubleshooting/a2a_diagnostics.py
   ```

## Docker Examples

### Build and Run Single Agent

```bash
cd docker
docker build -t weather-agent .
docker run -p 8080:8080 weather-agent
```

### Multi-Agent Setup with Docker Compose

```bash
cd docker
docker-compose up -d
```

This starts:
- Weather Agent on port 8080
- Transport Agent on port 8081
- Travel Planner on port 8082
- Nginx load balancer on port 80

## Kubernetes Examples

### Deploy to Kubernetes

```bash
cd kubernetes
kubectl apply -f weather-agent-deployment.yaml
```

### Check deployment status

```bash
kubectl get pods -l app=weather-agent
kubectl get services
kubectl get ingress
```

## Configuration

### Environment Variables

Create a `.env` file with:

```env
# Agent Configuration
AGENT_NAME=weather_agent
AGENT_PORT=8080
AGENT_HOST=0.0.0.0

# Security
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256

# External Services
WEATHER_API_KEY=your-weather-api-key
PAYMENT_SERVICE_URL=http://payment-service:8080
NOTIFICATION_SERVICE_URL=http://notification-service:8081

# Monitoring
PROMETHEUS_PORT=8000
METRICS_ENABLED=true

# Logging
LOG_LEVEL=INFO
```

## Testing

### Run Unit Tests

```bash
pytest tests/
```

### Run Integration Tests

```bash
pytest tests/integration/
```

### Load Testing

```bash
# Install load testing tools
pip install locust

# Run load tests
locust -f tests/load_test.py --host=http://localhost:8080
```

## Troubleshooting

### Common Issues

1. **Port already in use:**
   ```bash
   # Find process using port
   lsof -i :8080
   
   # Kill process
   kill -9 <PID>
   ```

2. **Module not found errors:**
   ```bash
   # Ensure virtual environment is activated
   source venv/bin/activate
   
   # Reinstall dependencies
   pip install -r requirements.txt
   ```

3. **Docker build fails:**
   ```bash
   # Clean Docker cache
   docker system prune -a
   
   # Rebuild without cache
   docker build --no-cache -t weather-agent .
   ```

### Diagnostic Tools

1. **Check agent health:**
   ```bash
   curl http://localhost:8080/health
   ```

2. **Validate agent card:**
   ```bash
   curl http://localhost:8080/.well-known/agent-card.json | jq
   ```

3. **Run full diagnostics:**
   ```bash
   python troubleshooting/a2a_diagnostics.py
   ```

## Production Deployment

### Security Checklist

- [ ] Enable HTTPS/TLS
- [ ] Configure JWT authentication
- [ ] Set up proper firewall rules
- [ ] Enable security headers
- [ ] Configure rate limiting
- [ ] Set up monitoring and alerting

### Performance Optimization

- [ ] Configure connection pooling
- [ ] Enable response caching
- [ ] Set up load balancing
- [ ] Configure auto-scaling
- [ ] Optimize database queries
- [ ] Enable compression

### Monitoring Setup

- [ ] Deploy Prometheus
- [ ] Configure Grafana dashboards
- [ ] Set up log aggregation
- [ ] Configure health checks
- [ ] Set up alerting rules

## Additional Resources

- [Google Agent ADK Documentation](https://cloud.google.com/agent-development-kit)
- [A2A Protocol Specification](https://github.com/google/agent-protocol)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Docker Documentation](https://docs.docker.com/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)

## Support

For issues with the code examples:

1. Check the troubleshooting section above
2. Review the diagnostic output
3. Check the GitHub issues
4. Refer to the main book content for detailed explanations
