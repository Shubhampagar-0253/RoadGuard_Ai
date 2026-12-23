import streamlit as st

from frontend.utils.api import APIError, get_json


st.set_page_config(
    page_title="RoadGuard AI",
    page_icon="🛣️",
    layout="wide"
)

st.title("🛣️ RoadGuard AI")
st.subheader("AI-powered road damage detection and inspection")
st.write(
    "Review inspection activity and damage detections from the trained "
    "RoadGuard model."
)
st.divider()

try:
    data = get_json("/analytics/")
except APIError as error:
    st.error(str(error))
    st.info("Start the backend API, then refresh this page.")
else:
    summary = data.get("summary", {})
    total_inspections = summary.get("total_inspections", 0)
    total_detections = summary.get("total_detections", 0)
    average_detections = summary.get("average_detections_per_inspection", 0)
    average_confidence = summary.get("average_confidence", 0)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total inspections", total_inspections)
    col2.metric("Total detections", total_detections)
    col3.metric("Avg. detections / inspection", average_detections)
    col4.metric("Avg. detection confidence", f"{average_confidence:.1%}")

    st.divider()
    left, right = st.columns([2, 1])

    with left:
        st.subheader("Detections by damage class")
        distribution = data.get("class_distribution", [])
        if distribution:
            st.bar_chart({
                item["class_name"]: item["count"]
                for item in distribution
            })
        else:
            st.info("No class-distribution data is available yet.")

    with right:
        st.subheader("Inspection summary")
        st.metric(
            "Most detected class",
            summary.get("most_detected_class") or "None"
        )
        st.caption(
            "Detection confidence is the model's score, not a measured "
            "per-class accuracy metric."
        )

    daily_inspections = data.get("daily_inspections", [])
    if daily_inspections:
        st.subheader("Inspections over time")
        st.line_chart({
            item["date"]: item["count"]
            for item in daily_inspections
        })
