# HD Map QA Visualization Tool

A Python and Streamlit application that checks lane-level GeoJSON data for possible quality problems.

The tool finds errors and displays them in a table and on a visual map.

## Features

- Upload GeoJSON or JSON files
- Detect missing lane connections
- Detect references to lanes that do not exist
- Find disconnected lane segments
- Find invalid coordinates
- Detect large coordinate jumps
- Check invalid geometry
- Display results in a table
- Highlight errors on a map
- Run automated tests with Pytest

## Technologies

- Python
- Streamlit
- GeoJSON
- Shapely
- Pandas
- Matplotlib
- OpenCV
- NumPy
- Pytest

## Project Structure

    hd-map-qa/
    ├── app.py
    ├── validator.py
    ├── requirements.txt
    ├── pytest.ini
    ├── README.md
    ├── data/
    │   ├── sample.geojson
    │   └── valid-sample.geojson
    └── tests/
        ├── conftest.py
        └── test_validator.py

## Installation

Clone the repository:

    git clone https://github.com/siankop22/hd-map-qa.git
    cd hd-map-qa

Create and activate a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install the required packages:

    python -m pip install --upgrade pip
    pip install -r requirements.txt

## Run the Tests

    python -m pytest -q

Expected result:

    2 passed

## Run the Application

    python -m streamlit run app.py

Open:

    http://localhost:8501

If no file is uploaded, the application automatically uses:

    data/sample.geojson

## Validation Checks

The tool checks for:

- Missing lane connections
- Missing referenced lanes
- Gaps between connected lanes
- Invalid longitude and latitude values
- Large jumps between nearby points
- Invalid geometry types
- Lanes with fewer than two points

## Expected GeoJSON Properties

Each lane should contain:

- A unique `id`
- A `LineString` geometry
- At least two coordinate points
- A `next_id` or `"terminal": true`

## How It Works

    GeoJSON file
          ↓
    Read lane data
          ↓
    Run validation checks
          ↓
    Create issue list
          ↓
    Display table and map

## Limitations

- Uses simple two-dimensional distance calculations
- Assumes longitude and latitude coordinates
- Does not automatically repair data
- Does not check complex intersections
- Intended as a data-inspection prototype

## Author

Thang Sian Kop

- GitHub: https://github.com/siankop22
- LinkedIn: https://www.linkedin.com/in/thang-sian-kop/
