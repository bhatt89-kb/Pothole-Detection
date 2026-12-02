import os
import time
import cv2
import csv
from src.detection import detect_potholes

DATASET_DIR = "dataset"
CLASSES = {"normal": 0, "pothole": 1}
VALID_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


def evaluate_dataset():
    start_time = time.time()
    tp = fp = tn = fn = 0
    total_images = 0
    unreadable = 0
    records = []

    print("Starting evaluation...", flush=True)

    for folder_name, ground_truth in CLASSES.items():
        folder_path = os.path.join(DATASET_DIR, folder_name)
        if not os.path.isdir(folder_path):
            print(f"Warning: Folder not found -> {folder_path}", flush=True)
            continue

        files = sorted(os.listdir(folder_path))
        print(f"Scanning '{folder_name}' ({len(files)} files)...", flush=True)

        for filename in files:
            if not filename.lower().endswith(VALID_EXTS):
                continue

            img_path = os.path.join(folder_path, filename)
            image = cv2.imread(img_path)

            if image is None:
                unreadable += 1
                continue

            total_images += 1
            if total_images % 10 == 0:
                print(f"[{total_images}] {filename} ({time.time() - start_time:.1f}s)", flush=True)

            _, _, detected_count = detect_potholes(image)
            predicted = 1 if detected_count > 0 else 0

            if ground_truth == 1 and predicted == 1:
                tp += 1
                outcome = "TP"
            elif ground_truth == 0 and predicted == 1:
                fp += 1
                outcome = "FP"
            elif ground_truth == 0 and predicted == 0:
                tn += 1
                outcome = "TN"
            else:
                fn += 1
                outcome = "FN"

            records.append([filename, folder_name, detected_count, predicted, outcome])

    elapsed = time.time() - start_time
    accuracy = (tp + tn) / total_images if total_images else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    os.makedirs("output", exist_ok=True)
    csv_path = os.path.join("output", "evaluation_results.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["filename", "ground_truth", "boxes_detected", "predicted", "outcome"])
        writer.writerows(records)

    print("\n" + "=" * 45, flush=True)
    print("DATASET EVALUATION SUMMARY", flush=True)
    print("=" * 45, flush=True)
    print(f"Total Evaluated Images : {total_images} (in {elapsed:.1f}s)", flush=True)
    if unreadable:
        print(f"Unreadable/Skipped     : {unreadable}", flush=True)
    print("-" * 45, flush=True)
    print(f"True Positives  (TP)   : {tp}  (Pothole detected)", flush=True)
    print(f"False Negatives (FN)   : {fn}  (Pothole missed)", flush=True)
    print(f"True Negatives  (TN)   : {tn}  (Normal road clean)", flush=True)
    print(f"False Positives (FP)   : {fp}  (Normal road false alarm)", flush=True)
    print("-" * 45, flush=True)
    print(f"Accuracy               : {accuracy * 100:.2f}%", flush=True)
    print(f"Precision              : {precision * 100:.2f}%", flush=True)
    print(f"Recall (Sensitivity)   : {recall * 100:.2f}%", flush=True)
    print(f"F1-Score               : {f1 * 100:.2f}%", flush=True)
    print("=" * 45, flush=True)
    print(f"Detailed per-image results saved to: {csv_path}", flush=True)


if __name__ == "__main__":
    evaluate_dataset()