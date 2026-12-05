FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Install CPU-only PyTorch
RUN pip install --no-cache-dir --retries 10 --timeout 120 \
    --index-url https://download.pytorch.org/whl/cpu \
    torch==2.5.1+cpu torchvision==0.20.1+cpu

# Install remaining dependencies
RUN pip install --no-cache-dir --retries 10 --timeout 120 \
    -r requirements.txt

COPY . .

CMD ["rq", "worker", "detections", "--url", "redis://host.docker.internal:6379/0"]