
import cv2
import matplotlib.pyplot as plt
from pathlib import Path

from src.preprocessing import preprocess_image
from src.detection import detect_potholes


# Get project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Select dataset category
CATEGORY = "pothole"

# Dataset path
dataset_path = BASE_DIR / "dataset" / CATEGORY

# Output directory
output_path = BASE_DIR / "output"
output_path.mkdir(exist_ok=True)

# Supported image formats
extensions = {".jpg", ".jpeg", ".png", ".bmp"}

# Get all images
images = sorted([
    p for p in dataset_path.rglob("*")
    if p.is_file() and p.suffix.lower() in extensions
])

if not images:

    print("No images found in:", dataset_path)

else:

    # Select first image
    image_path = images[0]

    print("\nProcessing image:", image_path.name)
    print("Category:", CATEGORY)

    # Step 1: Image preprocessing
    processed = preprocess_image(image_path)

    if processed is not None:

        original, gray, blur, edges = processed

        # Step 2: Pothole detection
        detected, mask, count = detect_potholes(original)

        print("\nDetection completed!")
        print("Potential pothole regions:", count)

        # Convert images for Matplotlib
        original_rgb = cv2.cvtColor(
            original, cv2.COLOR_BGR2RGB
        )

        detected_rgb = cv2.cvtColor(
            detected, cv2.COLOR_BGR2RGB
        )

        # Step 3: Display all results
        plt.figure(figsize=(14, 9))

        plt.subplot(2, 3, 1)
        plt.imshow(original_rgb)
        plt.title("Original Image")
        plt.axis("off")

        plt.subplot(2, 3, 2)
        plt.imshow(gray, cmap="gray")
        plt.title("Grayscale")
        plt.axis("off")

        plt.subplot(2, 3, 3)
        plt.imshow(blur, cmap="gray")
        plt.title("Gaussian Blur")
        plt.axis("off")

        plt.subplot(2, 3, 4)
        plt.imshow(edges, cmap="gray")
        plt.title("Canny Edge Detection")
        plt.axis("off")

        plt.subplot(2, 3, 5)
        plt.imshow(mask, cmap="gray")
        plt.title("Threshold Mask")
        plt.axis("off")

        plt.subplot(2, 3, 6)
        plt.imshow(detected_rgb)
        plt.title(f"Detected Regions: {count}")
        plt.axis("off")

        plt.tight_layout()

        # Save detection image
        result_file = output_path / f"{CATEGORY}_result.jpg"

        cv2.imwrite(str(result_file), detected)

        # Save threshold mask
        mask_file = output_path / f"{CATEGORY}_mask.jpg"

        cv2.imwrite(str(mask_file), mask)

        print("\nResults saved successfully!")
        print("Detection image:", result_file)
        print("Threshold mask:", mask_file)

        plt.show()
