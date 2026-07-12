
from fastapi import FastAPI
import cv2
import torch
import numpy as np
import os
import base64
from ultralytics import YOLO

from model import LSTMModel
from tracker import assign_tracks
from decision import decision

app = FastAPI()

yolo = YOLO("yolov8n.pt")

device = "cpu"

model_lstm = LSTMModel()

model_lstm.load_state_dict(
    torch.load(
        "lstm_model.pth",
        map_location=device
    )
)

model_lstm.eval()

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

image_folder = os.path.join(
    BASE_DIR,
    "dataset"
)

images = sorted([
    f for f in os.listdir(image_folder)
    if f.endswith(".jpg")
    or f.endswith(".png")
])

print(f"✅ Total Images Loaded: {len(images)}")

frame_index = 0

track_history = {}

def estimate_distance(box_height):

    if box_height <= 0:
        return 999

    return round((1500 / box_height), 1)

def predict_future(seq):

    if len(seq) < 8:
        return None

    x = np.array(
        seq[-8:],
        dtype=np.float32
    )

    # normalize
    x[:,0] /= 1280
    x[:,1] /= 720
    x[:,2] /= 1280
    x[:,3] /= 720

    x = torch.tensor(x).unsqueeze(0)

    with torch.no_grad():

        delta = model_lstm(x).numpy()[0]

    last_x = seq[-1][0]
    last_y = seq[-1][1]

    fx = last_x + delta[0] * 1280
    fy = last_y + delta[1] * 720

    return fx, fy

@app.get("/live")
def live():

    global frame_index

    try:

        if frame_index >= len(images):
            frame_index = 0

        img_path = os.path.join(
            image_folder,
            images[frame_index]
        )

        frame = cv2.imread(img_path)

        frame_index += 1

        if frame is None:

            return {
                "error": "Image load failed"
            }

        results = yolo(frame)[0]

        detections = []
        all_boxes = []

        for box in results.boxes:

            conf = float(box.conf[0])

            if conf < 0.4:
                continue

            x1, y1, x2, y2 = box.xyxy[0].tolist()

            cx = (x1 + x2) / 2
            cy = (y1 + y2) / 2

            cls = int(box.cls[0])

            detections.append((cx, cy))

            all_boxes.append({
                "x1": x1,
                "y1": y1,
                "x2": x2,
                "y2": y2,
                "cx": cx,
                "cy": cy,
                "cls": cls
            })

        assigned = assign_tracks(detections)

        current_ids = set(assigned.keys())

        old_keys = list(track_history.keys())

        for old_id in old_keys:

            if old_id not in current_ids:
                del track_history[old_id]

        objects = []

        assigned_items = list(assigned.items())

        for i in range(min(len(assigned_items), len(all_boxes))):

            tid, (cx, cy) = assigned_items[i]

            box = all_boxes[i]

            x1 = box["x1"]
            y1 = box["y1"]
            x2 = box["x2"]
            y2 = box["y2"]

            cls = box["cls"]

            label = yolo.names[cls]

            if tid not in track_history:
                track_history[tid] = []

            if len(track_history[tid]) > 0:

                prev = track_history[tid][-1]

                vx = cx - prev[0]
                vy = cy - prev[1]

            else:
                vx = 0
                vy = 0

            track_history[tid].append([
                cx,
                cy,
                vx,
                vy
            ])

            if len(track_history[tid]) > 20:
                track_history[tid].pop(0)

            future = predict_future(
                track_history[tid]
            )

            h = y2 - y1

            distance = estimate_distance(h)

            risk, action, siren = decision(
                cx,
                cy,
                future
            )

            if risk == "HIGH":
                reason = "Path Intersection"

            else:
                reason = "No Path Intersection"

            color = (0,255,0)

            if risk == "HIGH":
                color = (0,0,255)

            elif risk == "MEDIUM":
                color = (0,255,255)

            cv2.rectangle(
                frame,
                (int(x1), int(y1)),
                (int(x2), int(y2)),
                color,
                2
            )

            cv2.putText(
                frame,
                f"{label} {distance}m",
                (int(x1), int(y1)-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )

            cv2.putText(
                frame,
                f"{risk} | {action}",
                (int(x1), int(y2)+20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )

            objects.append({

                "id": int(tid),

                "label": label,

                "distance": float(distance),

                "risk": risk,

                "action": action,

                "siren": siren,

                "reason": reason
            })

        _, buffer = cv2.imencode(
            ".jpg",
            frame
        )

        img_base64 = base64.b64encode(
            buffer
        ).decode("utf-8")

        return {

            "image": img_base64,

            "objects": objects
        }

    except Exception as e:

        return {

            "error": str(e)
        }
