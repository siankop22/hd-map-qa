from validator import validate_geojson


def test_finds_missing_connection():
    document = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {"id": "lane-a"},
                "geometry": {
                    "type": "LineString",
                    "coordinates": [[0.0, 0.0], [0.1, 0.1]],
                },
            }
        ],
    }

    issues = validate_geojson(document)
    issue_types = {issue.issue_type for issue in issues}

    assert "missing_lane_connection" in issue_types


def test_clean_terminal_lane_has_no_issue():
    document = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {"id": "lane-a", "terminal": True},
                "geometry": {
                    "type": "LineString",
                    "coordinates": [[0.0, 0.0], [0.001, 0.001]],
                },
            }
        ],
    }

    assert validate_geojson(document) == []
