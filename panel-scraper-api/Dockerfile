# Use the official Microsoft Playwright Python image (it includes all system dependencies for the browser)
FROM mcr.microsoft.com/playwright/python:v1.42.0-jammy

# Set environment variables
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copy requirements and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose the port (Render populates the PORT env var automatically)
EXPOSE 8000

# Start the FastAPI application
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
