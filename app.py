
import streamlit as st
import cv2
import numpy as np
from PIL import Image
from pathlib import Path

from src.detection import detect_potholes


# Page configuration
st.set_page_config(
    page_title="Pothole Detection System",
    page_icon="🛣️",
    layout="wide"
)


# Custom CSS
st.markdown("""
<style>
.main {
    background-color: #f5f7fa;
}

.title {
    text-align: center;
    font-size: 38px;
    font-weight: bold;
    color: #1f2937;
}

.subtitle {
    text-align: center;
    color: #64748b;
    font-size: 16px;
}

</style>
""", unsafe_allow_html=True)


# Application heading
st.markdown(
    '<div class="title">🛣️ Pothole Detection System</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Road Damage Detection Using Image Processing</div>',
    unsafe_allow_html=True
)

st.divider()


# Sidebar
st.sidebar.title("About Project")

st.sidebar.write(
    "This application uses OpenCV image processing "
    "to identify potential pothole regions in road images."
)

st.sidebar.info(
    "Techniques: Grayscale, Gaussian Blur, "
    "Adaptive Thresholding, Morphology and Contours."
)


# Upload image
st.subheader("Upload Road Image")

uploaded_file = st.file_uploader(
    "Choose a road image",
    type=["jpg", "jpeg", "png"]
)


if uploaded_file is not None:

    # Read uploaded image
    pil_image = Image.open(uploaded_file).convert("RGB")

    image = np.array(pil_image)

    # Convert RGB to BGR
    image_bgr = cv2.cvtColor(
        image,
        cv2.COLOR_RGB2BGR
    )

    # Resize image
    image_bgr = cv2.resize(image_bgr, (640, 480))

    # Display original image
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Original Image")
        st.image(
            cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB),
            use_container_width=True
        )

    # Detection button
    if st.button("🔍 Detect Potholes", use_container_width=True):

        with st.spinner("Analyzing road image..."):

            # Run detection
            result, mask, count = detect_potholes(image_bgr)

            # Convert BGR to RGB
            result_rgb = cv2.cvtColor(
                result,
                cv2.COLOR_BGR2RGB
            )

            # Display result
            with col2:
                st.subheader("Detection Result")
                st.image(
                    result_rgb,
                    use_container_width=True
                )

            # Display count
            st.divider()

            st.subheader("Detection Summary")

            metric_col1, metric_col2 = st.columns(2)

            with metric_col1:
                st.metric(
                    "Potential Pothole Regions",
                    count
                )

            with metric_col2:
                if count > 0:
                    st.warning(
                        "Potential road damage detected. "
                        "Please review the highlighted regions."
                    )
                else:
                    st.success(
                        "No potential pothole regions detected."
                    )

            # Show threshold mask
            with st.expander("View Processing Mask"):

                st.image(
                    mask,
                    caption="Black-Hat + Otsu Threshold Mask",
                    clamp=True)

            # Download result
            success, encoded_image = cv2.imencode(
                ".jpg",
                result
            )

            if success:
                st.download_button(
                    "⬇️ Download Detection Result",
                    data=encoded_image.tobytes(),
                    file_name="pothole_detection_result.jpg",
                    mime="image/jpeg",
                    use_container_width=True
                )

else:

    st.info("Please upload a road image to begin detection.")

    st.write(
        "Supported formats: JPG, JPEG and PNG."
    )


# Footer
st.divider()

st.caption(
    "Pothole Detection System | Built using Python, "
    "OpenCV, NumPy and Streamlit"
)
