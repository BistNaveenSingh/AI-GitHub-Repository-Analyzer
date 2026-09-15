FROM python:3.11-slim

# Install git (needed for cloning repos)
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for caching
# Pre-install PyTorch CPU-only to avoid massive CUDA GPU drivers
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create data directory
RUN mkdir -p data

# Expose ports
EXPOSE 8000 8501

# Start script
COPY start.sh .
RUN chmod +x start.sh

CMD ["./start.sh"]
