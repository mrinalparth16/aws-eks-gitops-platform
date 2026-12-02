# Backend Dockerfile
# Multi-stage-friendly single stage for simplicity.

FROM python:3.12-slim

# Set working directory
WORKDIR /app


# Copy and install Python dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

#adding a new non-root user
RUN useradd -m appuser

# Copy application source
COPY . .

RUN chown -R appuser:appuser /app

#switch user
USER appuser

# Expose the API port
EXPOSE 8000

# Run with uvicorn; host 0.0.0.0 makes it reachable from outside the container
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
