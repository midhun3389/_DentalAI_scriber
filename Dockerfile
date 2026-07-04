# ==========================================
# Build Stage: Compile and Install Packages
# ==========================================
FROM python:3.12-slim AS builder

WORKDIR /build

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# ==========================================
# Run Stage: Execute Application securely
# ==========================================
FROM python:3.12-slim AS runner

WORKDIR /app

# Copy installed python modules from builder stage
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copy the application source code files into container
COPY . .

# Environment Defaults inside the container
ENV APP_ENV=production
ENV LOG_LEVEL=INFO
ENV HOST=0.0.0.0
ENV PORT=8000

# Expose server port
EXPOSE 8000

# Create a non-root system user and assign execution rights
RUN useradd -u 10001 appuser && chown -R appuser:appuser /app
USER appuser

# Run server with Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
