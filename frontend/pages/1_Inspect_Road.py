import base64
import binascii
from collections import Counter

import streamlit as st

from frontend.utils.api import APIError, inspect_image


st.set_page_config(
    page_title="Inspect Road | RoadGuard AI",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 Inspect a road")
st.write(
    "Upload a road image to detect surface damage. Results are model "
    "predictions and should be reviewed before operational use."
)

confidence_percent = st.slider(
    "Minimum detection confidence",
    min_value=1,
    max_value=50,
    value=1,
    step=1,
    format="%d%%",
    help=(
        "A lower threshold can reveal additional classes, but may also "
        "include more false positives."
    )
)
st.caption(
    "Confidence is not accuracy. Review low-confidence detections before "
    "using them for decisions."
)

uploaded_file = st.file_uploader(
    "Road image",
    type=["jpg", "jpeg", "png", "webp"],
    max_upload_size=10
)

if uploaded_file is None:
    st.session_state.pop("inspection_result", None)
else:
    upload_key = (uploaded_file.name, uploaded_file.size)
    if st.session_state.get("inspection_upload_key") != upload_key:
        st.session_state["inspection_upload_key"] = upload_key
        st.session_state.pop("inspection_result", None)

    preview, details = st.columns([2, 1])
    with preview:
        st.image(uploaded_file, caption=uploaded_file.name, use_container_width=True)
    with details:
        st.caption(f"File size: {uploaded_file.size / (1024 * 1024):.2f} MB")
        st.caption("Maximum accepted size: 10 MB")

    if st.button("Analyze road image", type="primary"):
        st.session_state.pop("inspection_result", None)
        with st.spinner("Analyzing image..."):
            try:
                result = inspect_image(
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type or "application/octet-stream",
                    confidence_percent / 100
                )
            except APIError as error:
                st.error(str(error))
            else:
                st.session_state["inspection_result"] = result

result = st.session_state.get("inspection_result")
if result:
    detections = result.get("detections", [])
    st.divider()
    st.subheader("Inspection results")

    col1, col2, col3 = st.columns(3)
    col1.metric("Inspection ID", result.get("inspection_id", "N/A"))
    col2.metric("Detected objects", len(detections))
    col3.metric(
        "Model confidence threshold",
        f'{result.get("confidence_threshold", 0):.0%}'
    )

    image_result = result.get("annotated_image")
    if (
        isinstance(image_result, dict)
        and image_result.get("encoding") == "base64"
        and isinstance(image_result.get("data"), str)
    ):
        try:
            annotated_image = base64.b64decode(
                image_result["data"],
                validate=True
            )
        except (binascii.Error, ValueError):
            st.error("The API returned an invalid annotated image.")
        else:
            st.image(
                annotated_image,
                caption="Detected damage",
                use_container_width=True
            )
    else:
        st.error("The API did not return an annotated image.")

    class_summary = result.get("class_summary", [])
    if class_summary:
        st.subheader("Results for every damage class")
        st.bar_chart({
            item["class_name"]: item["detection_count"]
            for item in class_summary
        })
        st.dataframe(
            [
                {
                    "Class": item["class_name"],
                    "Detections": item["detection_count"],
                    "Highest box confidence": (
                        f'{item["max_confidence"]:.1%}'
                        if item["max_confidence"] is not None
                        else "No detections"
                    )
                }
                for item in class_summary
            ],
            hide_index=True,
            use_container_width=True
        )
        st.caption(
            "A zero means no box for that class passed the model's "
            "confidence threshold; it does not prove that the class "
            "is absent from the image."
        )
    elif detections:
        class_counts = Counter(
            detection.get("class_name", "Unknown")
            for detection in detections
        )
        st.subheader("Predicted damage classes")
        st.bar_chart(dict(class_counts))

    if detections:
        for index, detection in enumerate(detections, start=1):
            class_name = detection.get("class_name", "Unknown")
            confidence = float(detection.get("confidence", 0))
            bounding_box = detection.get("bounding_box", {})
            with st.expander(
                f"{index}. {class_name} — {confidence:.1%} confidence"
            ):
                st.write(
                    "Bounding box (x1, y1, x2, y2): "
                    f'{bounding_box.get("x1", "N/A")}, '
                    f'{bounding_box.get("y1", "N/A")}, '
                    f'{bounding_box.get("x2", "N/A")}, '
                    f'{bounding_box.get("y2", "N/A")}'
                )
    else:
        st.info("No road damage box met the current confidence threshold.")
