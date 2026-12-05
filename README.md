# Async YOLO Inference API

## About the Project

The Async YOLO Inference API is a backend application that allows users to upload images and detect objects using the YOLO object detection model.

The application uses asynchronous processing to handle image uploads without requiring users to wait for previous inference tasks to finish. When an image is uploaded, FastAPI assigns it a unique job ID and adds the task to a Redis queue. Redis manages the queued jobs, while an RQ worker processes them in the background by performing YOLO inference.

Once processing is complete, users can retrieve the job status and object detection results in JSON format using the corresponding job ID.

The application also provides a health check endpoint to monitor API and Redis connectivity.

## System Architecture

The application follows an asynchronous job-processing architecture.

```text
        User
         |
         v
    Image Upload
         |
         v
      FastAPI
         |
         v
    Redis Queue
         |
         v
    RQ Worker
    (Docker)
         |
         v
    YOLO Model
         |
         v
  Object Detection
         |
         v
   Store Job Result
         |
         v
  Job Status Endpoint
         |
         v
    JSON Response
```

### Workflow

1. The user uploads an image through the FastAPI endpoint.
2. FastAPI validates the image and assigns a unique job ID.
3. The image is saved, and the job is added to the Redis queue.
4. The RQ worker picks up the queued job and performs inference using YOLO.
5. The detection results are stored as the job result.
6. The user can retrieve the job status and detection results using the job ID.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Primary programming language |
| FastAPI | Building REST API endpoints |
| YOLO (Ultralytics) | Object detection |
| Redis | Managing the job queue |
| RQ (Redis Queue) | Background job processing |
| Docker | Containerizing the worker |
| Uvicorn | Running the FastAPI application |

## Project Structure

```text
Async-YOLO-Inference-API/
│
├── main.py              # FastAPI application and API endpoints
├── tasks.py             # YOLO inference background task
├── requirements.txt     # Python dependencies
├── Dockerfile           # Docker configuration for the worker
├── .dockerignore        # Files excluded from Docker build context
│
├── uploads/             # Uploaded images
│
└── README.md            # Project documentation
```

## Getting Started

### Prerequisites

Make sure the following are installed:

- Python 3.11
- Docker Desktop
- Redis
- Git (optional)

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
```

Navigate to the project directory:

```bash
cd Async-YOLO-Inference-API
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```cmd
.venv\Scripts\activate.bat
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start Redis

Start a Redis container using Docker:

```bash
docker run -d --name redis -p 6379:6379 redis:latest
```

If the Redis container already exists, start it using:

```bash
docker start redis
```

Verify the Redis connection:

```bash
docker exec redis redis-cli ping
```

Expected output:

```text
PONG
```

## Running the Application

The application requires three components to run:

### 1. Start the FastAPI Server

Open a terminal in the project directory and execute:

```bash
uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

### 2. Build the Docker Worker Image

Open another terminal in the project directory and execute:

```bash
docker build -t yolo-worker .
```

This builds the Docker image containing the dependencies required for background YOLO inference.

### 3. Start the RQ Worker

For the first run:

```bash
docker run --name yolo-worker --add-host=host.docker.internal:host-gateway -v "%cd%:/app" yolo-worker
```

For subsequent runs, start the existing container:

```bash
docker start yolo-worker
```

The worker listens for jobs in the Redis queue and processes them in the background.

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | Checks API and Redis connectivity |
| `/detect` | POST | Uploads an image and submits an inference job |
| `/jobs/{job_id}` | GET | Retrieves job status and detection results |

### 1. Health Check

**Endpoint:** `GET /health`

Checks whether the API is running and Redis is connected.

Example response:

```json
{
  "api": "running",
  "redis": "connected"
}
```

### 2. Upload Image

**Endpoint:** `POST /detect`

Accepts an image upload, assigns a unique job ID and adds the inference task to the Redis queue.

Example response:

```json
{
  "message": "Image submitted successfully",
  "job_id": "68d89dbb-5fbc-43a2-8f51-ffa19800de89",
  "status": "queued"
}
```

### 3. Check Job Status

**Endpoint:** `GET /jobs/{job_id}`

Retrieves the processing status and results associated with the submitted job.

Example response after successful inference:

```json
{
  "job_id": "ab90d296-0a8b-4282-9413-e2acc2c362e1",
  "status": "finished",
  "result": {
    "status": "completed",
    "detections": [
      {
        "class": "person",
        "confidence": 0.9256422519683838,
        "box": [
          0,
          14.69836139678955,
          857.2490844726562,
          674.380859375
        ]
      }
    ]
  }
}
```

The detection result contains:

- **Class:** Detected object category.
- **Confidence:** Model confidence score.
- **Bounding Box:** Coordinates representing the detected object's location in the image.

## Key Features

- Asynchronous image processing.
- Unique job ID generation for tracking individual tasks.
- Redis-based job queuing.
- Background inference using RQ workers.
- YOLO-based object detection.
- Job status and result retrieval through REST API endpoints.
- Dockerized worker environment.
- Health monitoring for API and Redis connectivity.
- Automatic job retries for failed inference tasks.

## Future Improvements

- Develop a frontend dashboard for image uploads and result visualization.
- Support multiple background workers for parallel processing.
- Add persistent storage for inference results.
- Deploy the application to a cloud platform.
- Implement authentication and user-specific job tracking.

## License

This project is developed for educational and portfolio purposes.