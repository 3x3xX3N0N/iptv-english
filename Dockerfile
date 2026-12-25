FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY *.py .
COPY *.m3u .
COPY CHANNELS.md .

# Run the verification/processing scripts
CMD ["python", "verify_channels.py"]
