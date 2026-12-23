import streamlit as st

from frontend.utils.api import APIError, get_image, get_json


st.set_page_config(
    page_title="Inspection History | RoadGuard AI",
    page_icon="📋",
    layout="wide"
)

st.title("📋 Inspection history")
st.write("Review recent inspections and their saved images.")

try:
    data = get_json("/inspections/", params={"skip": 0, "limit": 100})
except APIError as error:
    st.error(str(error))
else:
    inspections = data.get("inspections", [])
    st.caption(f'{data.get("total", len(inspections))} inspections recorded')

    if not inspections:
        st.info("No inspections have been recorded yet.")
    else:
        for inspection in inspections:
            inspection_id = inspection.get("id")
            inspected_at = inspection.get("inspected_at") or "Unknown date"
            filename = inspection.get("filename") or "Unnamed image"
            count = inspection.get("total_detections", 0)
            with st.expander(
                f"#{inspection_id} · {filename} · {inspected_at} · "
                f"{count} detections"
            ):
                col1, col2 = st.columns(2)
                for column, image_type, caption in (
                    (col1, "original", "Original image"),
                    (col2, "annotated", "Annotated image")
                ):
                    with column:
                        try:
                            image = get_image(
                                f"/inspections/{inspection_id}/images/"
                                f"{image_type}"
                            )
                        except APIError as error:
                            st.warning(f"{caption} unavailable: {error}")
                        else:
                            st.image(image, caption=caption, use_container_width=True)

                detections = inspection.get("detections", [])
                if detections:
                    st.subheader("Predictions")
                    st.dataframe(
                        [
                            {
                                "Class": detection.get("class_name", "Unknown"),
                                "Confidence": (
                                    f'{detection.get("confidence", 0):.1%}'
                                ),
                                "Bounding box": detection.get(
                                    "bounding_box", {}
                                )
                            }
                            for detection in detections
                        ],
                        hide_index=True,
                        use_container_width=True
                    )
                else:
                    st.info("No damage detections were recorded.")
