# HD Map QA Visualization Tool

This project checks GeoJSON lane data for:

- Missing lane connections
- References to lanes that do not exist
- Disconnected lane segments
- Coordinates outside normal longitude and latitude limits
- Large jumps between nearby points
- Invalid geometry

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pytest -q
streamlit run app.py
```
