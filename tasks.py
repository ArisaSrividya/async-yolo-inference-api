from ultralytics import YOLO
from pathlib import Path

model = YOLO("yolo26n.pt")


def process_image(image_path):
    results = model(image_path, conf=0.5)
    result = results[0]

    class_ids = result.boxes.cls.tolist()
    confidences = result.boxes.conf.tolist()
    boxes = result.boxes.xyxy.tolist()

    detections = []

    for class_id, confidence, box in zip(
        class_ids, confidences, boxes
    ):
        detections.append({
            "class": result.names[int(class_id)],
            "confidence": confidence,
            "box": box
        })

    return {
        "status": "completed",
        "detections": detections
    }