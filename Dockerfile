# Multi-stage Docker build optimized for free-tier resources

# Stage 1: Build Frontend
FROM node:18-alpine AS frontend-builder
WORKDIR /app/frontend

COPY frontend/package.json frontend/yarn.lock ./
RUN yarn install --frozen-lockfile --network-timeout 100000

COPY frontend/ ./
RUN yarn build

# Stage 2: Final Image (Lightweight)
FROM python:3.11-slim

# Install system dependencies (minimal)
RUN apt-get update && apt-get install -y \
    curl \
    supervisor \
    nginx \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy backend requirements and install Python dependencies
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy ML pipeline requirements
RUN pip install --no-cache-dir scikit-learn joblib

# Copy application code
COPY backend/ backend/
COPY ml/ ml/
COPY models/ models/
COPY data/ data/
COPY reports/ reports/

# Copy frontend build from builder stage
COPY --from=frontend-builder /app/frontend/build /app/frontend/build

# Create directories
RUN mkdir -p /var/log/supervisor /app/logs

# Copy supervisor configuration
COPY docker/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Copy nginx configuration
COPY docker/nginx.conf /etc/nginx/sites-available/default

# Expose ports
EXPOSE 3000 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD curl -f http://localhost:8001/api/health || exit 1

# Start supervisor
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
