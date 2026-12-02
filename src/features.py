import cv2
import numpy as np


def extract_features(image):
    """Extracts a fast, fixed-length visual feature vector from a BGR road image."""
    img = cv2.resize(image, (256, 256), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    features = []

    # 1. Color distribution in lower road region (y: 90..256) vs upper region (y: 0..90)
    road_hsv = hsv[90:, :]
    for ch, bins, rng in [(0, 12, [0, 180]), (1, 8, [0, 256]), (2, 8, [0, 256])]:
        hist = cv2.calcHist([road_hsv], [ch], None, [bins], rng)
        hist = cv2.normalize(hist, hist).flatten()
        features.extend(hist)

    # 2. CLAHE + Median Blur on road region
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    blur = cv2.medianBlur(enhanced, 5)
    road_blur = blur[90:, :]

    # 3. Multi-scale Black-hat (dark cavities) & Top-hat (water reflections) stats
    for ksize in (21, 41):
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ksize, ksize))
        bh = cv2.morphologyEx(road_blur, cv2.MORPH_BLACKHAT, kernel)
        th = cv2.morphologyEx(road_blur, cv2.MORPH_TOPHAT, kernel)
        features.extend([
            float(np.mean(bh)),
            float(np.std(bh)),
            float(np.percentile(bh, 95)),
            float(np.mean(th)),
            float(np.std(th)),
            float(np.percentile(th, 95)),
        ])

    # 4. Spatial Grid Texture & Edge Density (3x3 grid over road region)
    edges = cv2.Canny(road_blur, 50, 150)
    laplacian = cv2.Laplacian(road_blur, cv2.CV_64F)
    sobelx = cv2.Sobel(road_blur, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(road_blur, cv2.CV_64F, 0, 1, ksize=3)
    grad_mag = np.sqrt(sobelx**2 + sobely**2)

    gh, gw = road_blur.shape
    step_h, step_w = gh // 3, gw // 3

    for r in range(3):
        for c in range(3):
            y1, y2 = r * step_h, (r + 1) * step_h
            x1, x2 = c * step_w, (c + 1) * step_w

            patch_blur = road_blur[y1:y2, x1:x2]
            patch_edges = edges[y1:y2, x1:x2]
            patch_lap = laplacian[y1:y2, x1:x2]
            patch_grad = grad_mag[y1:y2, x1:x2]

            features.extend([
                float(np.std(patch_blur)),
                float(np.count_nonzero(patch_edges)) / patch_edges.size,
                float(np.var(patch_lap)),
                float(np.mean(patch_grad)),
            ])

    return np.array(features, dtype=np.float32)