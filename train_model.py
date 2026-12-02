import os
import time
import warnings
import cv2
import joblib
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, precision_score, recall_score, f1_score
from src.features import extract_features

warnings.filterwarnings("ignore", category=UserWarning)

DATASET_DIR = "dataset"
CLASSES = {"normal": 0, "pothole": 1}
VALID_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")
MODEL_PATH = os.path.join("models", "pothole_classifier.joblib")


def load_dataset():
    X, y = [], []
    start = time.time()

    for folder_name, label in CLASSES.items():
        folder_path = os.path.join(DATASET_DIR, folder_name)
        files = sorted(os.listdir(folder_path))
        print(f"Extracting features from '{folder_name}' ({len(files)} files)...", flush=True)

        for fname in files:
            if not fname.lower().endswith(VALID_EXTS):
                continue
            img = cv2.imread(os.path.join(folder_path, fname))
            if img is None:
                continue
            X.append(extract_features(img))
            y.append(label)

    print(f"Feature extraction completed for {len(X)} images in {time.time() - start:.1f}s\n", flush=True)
    return np.array(X), np.array(y)


def build_model():
    # n_jobs=1 avoids multi-thread overhead during single-image Streamlit/evaluation inference
    clf1 = ExtraTreesClassifier(n_estimators=300, random_state=42, n_jobs=1)
    clf2 = RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=1)
    clf3 = GradientBoostingClassifier(n_estimators=200, learning_rate=0.08, max_depth=4, random_state=42)

    return VotingClassifier(
        estimators=[("et", clf1), ("rf", clf2), ("gb", clf3)],
        voting="soft"
    )


def train():
    X, y = load_dataset()

    # 1. 5-Fold Stratified Cross-Validation across all 695 images
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(build_model(), X, y, cv=cv, scoring="accuracy", n_jobs=1)
    print(f"5-Fold Cross-Validation Accuracy : {cv_scores.mean() * 100:.2f}% (+/- {cv_scores.std() * 100:.2f}%)\n")

    # 2. Strict 80/20 Train-Test Split (Unseen Test Set)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )
    eval_model = build_model()
    eval_model.fit(X_train, y_train)
    y_pred = eval_model.predict(X_test)

    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()

    print("=" * 48)
    print("UNSEEN TEST SET RESULTS (20% Hold-Out = 139 Images)")
    print("=" * 48)
    print(f"True Positives  (TP) : {tp}")
    print(f"False Negatives (FN) : {fn}")
    print(f"True Negatives  (TN) : {tn}")
    print(f"False Positives (FP) : {fp}")
    print("-" * 48)
    print(f"Accuracy             : {accuracy_score(y_test, y_pred) * 100:.2f}%")
    print(f"Precision            : {precision_score(y_test, y_pred) * 100:.2f}%")
    print(f"Recall (Sensitivity) : {recall_score(y_test, y_pred) * 100:.2f}%")
    print(f"F1-Score             : {f1_score(y_test, y_pred) * 100:.2f}%")
    print("=" * 48)
    print("\nDetailed Classification Report:")
    print(classification_report(y_test, y_pred, target_names=["Normal", "Pothole"]))

    # 3. Fit final production model on full dataset for Streamlit app deployment
    prod_model = build_model()
    prod_model.fit(X, y)
    os.makedirs("models", exist_ok=True)
    joblib.dump(prod_model, MODEL_PATH)
    print(f"Fast production model saved to: {MODEL_PATH}")


if __name__ == "__main__":
    train()