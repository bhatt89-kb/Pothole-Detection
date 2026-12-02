
import cv2


def preprocess_image(image_path):

    # Load original image
    image = cv2.imread(str(image_path))

    if image is None:
        print("Error: Unable to load image:", image_path)
        return None

    # Resize image
    resized = cv2.resize(image, (640, 480))

    # Convert to grayscale
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

    # Remove noise using Gaussian Blur
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Detect edges using Canny
    edges = cv2.Canny(blur, 50, 150)

    return resized, gray, blur, edges
