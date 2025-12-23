FROM python:3.9-slim-bullseye

WORKDIR /app

# Copy Python requirements and script
COPY requirements.txt .
COPY generate_charuco.py .

# Install Python packages
RUN pip install --no-cache-dir -r requirements.txt

