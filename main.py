from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4
import redis

from rq import Queue, Retry
from rq.job import Job
from rq.exceptions import NoSuchJobError

app = FastAPI(title="Async YOLO Inference API")

REDIS_URL = "redis://localhost:6379/0"

connection = redis.from_url(REDIS_URL)
queue = Queue("detections", connection=connection)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.get("/health")
def health():
    try:
        connection.ping()
        return {"api": "running", "redis": "connected"}
    except redis.RedisError:
        raise HTTPException(status_code=503, detail="Redis unavailable")


@app.post("/detect")
async def detect(image: UploadFile = File(...)):

    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Upload an image")

    job_id = str(uuid4())
    image_path = UPLOAD_DIR / f"{job_id}_{Path(image.filename or 'image').name}"

    contents = await image.read()

    if not contents:
        raise HTTPException(status_code=400, detail="Empty image")

    image_path.write_bytes(contents)

    from tasks import process_image

    job = queue.enqueue(
        process_image,
        f"/app/uploads/{image_path.name}",
        job_id=job_id,
        retry=Retry(max=3, interval=[10, 30, 60]),
        result_ttl=3600,
        failure_ttl=86400
    )

    return {
        "message": "Image submitted successfully",
        "job_id": job.id,
        "status": "queued"
    }


@app.get("/jobs/{job_id}")
def get_job_status(job_id: str):

    try:
        job = Job.fetch(job_id, connection=connection)
    except NoSuchJobError:
        raise HTTPException(status_code=404, detail="Job not found")

    status = job.get_status(refresh=True)

    response = {
        "job_id": job_id,
        "status": status
    }

    if status == "finished":
        response["result"] = job.result

    elif status == "failed":
        response["error"] = "Inference failed after retries"

    return response