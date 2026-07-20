from __future__ import annotations

import json
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from validator import validate_geojson


st.set_page_config(page_title="HD Map QA Tool", layout="wide")
st.title("HD Map QA Visualization Tool")
st.write(
    "Upload a GeoJSON file or use the sample file. "
    "The tool checks lane connections, coordinates, and geometry."
)

sample_path = Path("data/sample.geojson")

uploaded_file = st.file_uploader("Upload GeoJSON", type=["geojson", "json"])

connection_tolerance = st.sidebar.number_input(
    "Connection tolerance",
    min_value=0.000001,
    max_value=1.0,
    value=0.0005,
    format="%.6f",
)

max_segment_jump = st.sidebar.number_input(
    "Maximum point-to-point jump",
    min_value=0.000001,
    max_value=10.0,
    value=0.02,
    format="%.6f",
)

if uploaded_file is not None:
    document = json.load(uploaded_file)
else:
    document = json.loads(sample_path.read_text(encoding="utf-8"))

issues = validate_geojson(
    document,
    connection_tolerance=connection_tolerance,
    max_segment_jump=max_segment_jump,
)

issue_rows = [issue.to_dict() for issue in issues]

left, right = st.columns([1, 2])

with left:
    st.metric("Features", len(document.get("features", [])))
    st.metric("Problems found", len(issues))

    if issue_rows:
        st.dataframe(pd.DataFrame(issue_rows), use_container_width=True)
    else:
        st.success("No problems were found.")

with right:
    figure, axis = plt.subplots()

    issue_points = [
        (issue.x, issue.y)
        for issue in issues
        if issue.x is not None and issue.y is not None
    ]

    for feature in document.get("features", []):
        geometry = feature.get("geometry", {})
        if geometry.get("type") != "LineString":
            continue

        coordinates = geometry.get("coordinates", [])
        if len(coordinates) < 2:
            continue

        x_values = [point[0] for point in coordinates]
        y_values = [point[1] for point in coordinates]
        axis.plot(x_values, y_values, marker="o")

        lane_id = feature.get("properties", {}).get("id", "unknown")
        axis.text(x_values[0], y_values[0], str(lane_id))

    if issue_points:
        axis.scatter(
            [point[0] for point in issue_points],
            [point[1] for point in issue_points],
            marker="x",
            s=100,
        )

    axis.set_title("Lane Map and Flagged Locations")
    axis.set_xlabel("Longitude / X")
    axis.set_ylabel("Latitude / Y")
    axis.grid(True)
    st.pyplot(figure)

st.subheader("OpenCV inspection image")

valid_points = []
for feature in document.get("features", []):
    geometry = feature.get("geometry", {})
    if geometry.get("type") == "LineString":
        valid_points.extend(geometry.get("coordinates", []))

if valid_points:
    xs = [point[0] for point in valid_points]
    ys = [point[1] for point in valid_points]

    minimum_x, maximum_x = min(xs), max(xs)
    minimum_y, maximum_y = min(ys), max(ys)

    width = 900
    height = 500
    padding = 40
    image = np.full((height, width, 3), 255, dtype=np.uint8)

    def to_pixel(point):
        x_range = max(maximum_x - minimum_x, 1e-9)
        y_range = max(maximum_y - minimum_y, 1e-9)

        x_pixel = padding + int(
            (point[0] - minimum_x) / x_range * (width - 2 * padding)
        )
        y_pixel = height - padding - int(
            (point[1] - minimum_y) / y_range * (height - 2 * padding)
        )
        return x_pixel, y_pixel

    for feature in document.get("features", []):
        geometry = feature.get("geometry", {})
        if geometry.get("type") != "LineString":
            continue

        coordinates = geometry.get("coordinates", [])
        for first, second in zip(coordinates, coordinates[1:]):
            cv2.line(image, to_pixel(first), to_pixel(second), (60, 60, 60), 2)

    for issue in issues:
        if issue.x is not None and issue.y is not None:
            cv2.circle(image, to_pixel([issue.x, issue.y]), 9, (0, 0, 255), 2)

    st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_container_width=True)
