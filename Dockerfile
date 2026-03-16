# Use official Playwright Python image based on Ubuntu Jammy (Python 3.10/3.11)
FROM mcr.microsoft.com/playwright/python:v1.48.0-jammy

# Security: Set build-time variables for UID/GID to match host user
# This prevents permission issues with mounted volumes and improves security
ARG USER_ID=1000
ARG GROUP_ID=1000

# Security: Create a non-root user and group
RUN groupadd -g ${GROUP_ID} botgroup && \
    useradd -u ${USER_ID} -g botgroup -m botuser

# Set shell for better error handling
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# Set working directory
WORKDIR /app

# Install dependencies separately to leverage Docker cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Security: Set permissions early for the app directory
RUN chown -R botuser:botgroup /app

# Copy the rest of the application
# Use .dockerignore to skip venv, git, etc.
COPY . .

# Security: Final ownership fix after copying
RUN chown -R botuser:botgroup /app

# Switch to the non-root user
USER botuser

# Create necessary directories for persistence and ensure they are owned by botuser
RUN mkdir -p sessions data memory metrics downloads

# Set environment variables
# PYTHONUNBUFFERED=1 ensures logs are sent straight to terminal
ENV PYTHONUNBUFFERED=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    PYTHONPATH=/app/src

# Default command to run the agent manager
CMD ["python3", "src/agent_manager.py"]
