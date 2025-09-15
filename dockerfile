# Use Python 3.11 slim image for smaller size
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies including nginx
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    nginx \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy server requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire project
COPY . .

# Copy nginx configuration
COPY nginx.conf /etc/nginx/sites-available/default

# Copy mcp_server files to root of container


# Ensure stores data is copied


# Create stores directory if it doesn't exist

# Make startup script executable
RUN chmod +x start.sh

# Set environment variables
ENV PYTHONPATH=/app
ENV PORT=8000

# Expose port 80 (nginx) and 8000 (MCP server + Flask API)
EXPOSE 80 8000

# Use startup script to run both services
CMD ["./start.sh"]
