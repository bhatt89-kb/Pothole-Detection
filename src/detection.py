import os
import cv2
import joblib
import numpy as np
from src.features import extract_features

MODEL_PATH = os.path.join("models", "pothole_classifier.joblib")
_MODEL = None


def _get_model():
    global _MODEL
    if _MODEL is None and os.path.exists(MODEL_PATH):
        _MODEL = joblib.load(MODEL_PATH)
    return _MODEL


def detect_potholes(image):
    orig_h, orig_w = image.shape[:2]

    # Resize large images to standard width (640px) for fast, consistent morphology
    target_w = 640
    if orig_w > target_w:
        scale = target_w / float(orig_w)
        proc_img = cv2.resize(image, (target_w, int(orig_h * scale)), interpolation=cv2.INTER_AREA)
    else:
        scale = 1.0
        proc_img = image.copy()

    height, width = proc_img.shape[:2]
    image_area = height * width

    # 1. Generate OpenCV candidate mask
    hsv = cv2.cvtColor(proc_img, cv2.COLOR_BGR2HSV)
    green_mask = cv2.inRange(hsv, np.array([30, 40, 40]), np.array([90, 255, 255]))
    sky_mask = cv2.inRange(hsv, np.array([95, 30, 80]), np.array([135, 255, 255]))
    valid_color_mask = cv2.bitwise_not(cv2.bitwise_or(green_mask, sky_mask))

    gray = cv2.cvtColor(proc_img, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    blur = cv2.medianBlur(enhanced, 7)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51))
    blackhat = cv2.morphologyEx(blur, cv2.MORPH_BLACKHAT, kernel)
    tophat = cv2.morphologyEx(blur, cv2.MORPH_TOPHAT, kernel)
    combined = cv2.addWeighted(blackhat, 0.75, tophat, 0.25, 0)

    _, mask = cv2.threshold(combined, 40, 255, cv2.THRESH_BINARY)
    open_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, open_kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, close_kernel)

    roi = np.zeros((height, width), dtype=np.uint8)
    road_polygon = np.array([
        (int(width * 0.10), int(height * 0.25)),
        (int(width * 0.90), int(height * 0.25)),
        (width, height),
        (0, height)
    ], dtype=np.int32)
    cv2.fillPoly(roi, [road_polygon], 255)

    mask = cv2.bitwise_and(mask, roi)
    mask = cv2.bitwise_and(mask, valid_color_mask)

    # 2. ML Classifier Gate (eliminates false positives on normal roads)
    model = _get_model()
    confidence = 1.0
    if model is not None:
        feats = extract_features(image).reshape(1, -1)
        proba = model.predict_proba(feats)[0]
        pothole_prob = float(proba[1])
        confidence = pothole_prob

        if pothole_prob < 0.50:
            empty_mask = np.zeros((orig_h, orig_w), dtype=np.uint8)
            return image.copy(), empty_mask, 0

    # 3. Localize pothole contours when ML confirms pothole presence
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = []

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < image_area * 0.005 or area > image_area * 0.65:
            continue
        x, y, w, h = cv2.boundingRect(contour)
        if w > width * 0.90:
            continue
        boxes.append((area, x, y, x + w, y + h))

    # Sort largest contours first
    boxes.sort(key=lambda b: b[0], reverse=True)

    # Fallback: if ML is confident (>50%) but contours were subtle, highlight central road region
    if not boxes and model is not None:
        boxes.append((
            image_area * 0.15,
            int(width * 0.25),
            int(height * 0.40),
            int(width * 0.75),
            int(height * 0.85)
        ))

    # Filter nested boxes
    filtered_boxes = []
    for i, (_, x1, y1, x2, y2) in enumerate(boxes):
        is_inside = False
        area_i = (x2 - x1) * (y2 - y1)
        for j, (_, ox1, oy1, ox2, oy2) in enumerate(boxes):
            if i == j:
                continue
            area_j = (ox2 - ox1) * (oy2 - oy1)
            if area_j > area_i:
                ix1, iy1 = max(x1, ox1), max(y1, oy1)
                ix2, iy2 = min(x2, ox2), min(y2, oy2)
                if ix1 < ix2 and iy1 < iy2:
                    if ((ix2 - ix1) * (iy2 - iy1)) / area_i > 0.5:
                        is_inside = True
                        break
        if not is_inside:
            filtered_boxes.append((x1, y1, x2, y2))

    # 4. Draw final bounding boxes on original image
    result = image.copy()
    inv_scale = 1.0 / scale
    label_text = f"Pothole ({confidence * 100:.0f}%)" if model is not None else "Possible Pothole"

    for (x1, y1, x2, y2) in filtered_boxes[:3]:
        ox1, oy1 = int(x1 * inv_scale), int(y1 * inv_scale)
        ox2, oy2 = int(x2 * inv_scale), int(y2 * inv_scale)
        cv2.rectangle(result, (ox1, oy1), (ox2, oy2), (0, 255, 0), 2)
        cv2.putText(
            result, label_text, (ox1, max(oy1 - 10, 22)),
            cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0), 2
        )

    if scale != 1.0:
        mask = cv2.resize(mask, (orig_w, orig_h), interpolation=cv2.INTER_NEAREST)

    return result, mask, len(filtered_boxes[:3])