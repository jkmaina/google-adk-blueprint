# Dockerfile for production MCP agent deployment
FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    nodejs \
    npm \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash agent && \
    chown -R agent:agent /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/documents /app/logs && \
    chown -R agent:agent /app

# Switch to non-root user
USER agent

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "from production_deployment import health_check; import sys; sys.exit(0 if health_check()['status'] == 'healthy' else 1)"

# Expose port for health checks
EXPOSE 8080

# Set environment variables
ENV PYTHONPATH=/app
ENV ENVIRONMENT=production

# Run the agent
CMD ["python", "-m", "adk", "web", "--host", "0.0.0.0", "--port", "8080"]
