
# Use a minimal, optimized Python base image
FROM python:3.11-slim AS sensor-sim 

# Prevent Python from writing .pyc files and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container
WORKDIR /app

# Install system dependencies needed for compiling some packages (if required)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy your application code
COPY /src/sensor-sim.py .
# Expose Streamlit's default port
EXPOSE 8501

# Run the application, binding it to all network interfaces
CMD ["streamlit", "run", "sensor-sim.py", "--server.port=8501", "--server.address=0.0.0.0"]
