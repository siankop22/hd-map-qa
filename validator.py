from __future__ import annotations

from dataclasses import asdict, dataclass
from math import hypot
from typing import Any

from shapely.geometry import shape


@dataclass(frozen=True)
class Issue:
    lane_id: str
    issue_type: str
    message: str
    x: float | None = None
    y: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def distance(first: list[float], second: list[float]) -> float:
    return hypot(first[0] - second[0], first[1] - second[1])


def validate_geojson(
    document: dict[str, Any],
    connection_tolerance: float = 0.0005,
    max_segment_jump: float = 0.02,
) -> list[Issue]:
    features = document.get("features", [])
    issues: list[Issue] = []
    lanes: dict[str, dict[str, Any]] = {}

    for index, feature in enumerate(features):
        properties = feature.get("properties", {})
        lane_id = str(properties.get("id", f"feature-{index}"))
        lanes[lane_id] = feature

    for lane_id, feature in lanes.items():
        geometry = feature.get("geometry") or {}
        properties = feature.get("properties", {})
        geometry_type = geometry.get("type")
        coordinates = geometry.get("coordinates", [])

        if geometry_type != "LineString":
            issues.append(
                Issue(
                    lane_id,
                    "invalid_geometry",
                    f"Expected LineString but found {geometry_type}.",
                )
            )
            continue

        if not isinstance(coordinates, list) or len(coordinates) < 2:
            issues.append(
                Issue(
                    lane_id,
                    "invalid_geometry",
                    "A lane must contain at least two coordinate points.",
                )
            )
            continue

        try:
            geometry_object = shape(geometry)
            if not geometry_object.is_valid:
                issues.append(
                    Issue(
                        lane_id,
                        "invalid_geometry",
                        "The geometry is not valid.",
                    )
                )
        except Exception as exception:
            issues.append(
                Issue(
                    lane_id,
                    "invalid_geometry",
                    f"Could not read geometry: {exception}",
                )
            )
            continue

        for point_index, point in enumerate(coordinates):
            if not isinstance(point, list) or len(point) < 2:
                issues.append(
                    Issue(
                        lane_id,
                        "invalid_coordinate",
                        f"Coordinate {point_index} does not contain x and y.",
                    )
                )
                continue

            x, y = point[0], point[1]
            if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
                issues.append(
                    Issue(
                        lane_id,
                        "invalid_coordinate",
                        f"Coordinate {point_index} is not numeric.",
                    )
                )
                continue

            if not (-180 <= x <= 180 and -90 <= y <= 90):
                issues.append(
                    Issue(
                        lane_id,
                        "coordinate_out_of_range",
                        f"Coordinate {point_index} is outside longitude/latitude limits.",
                        float(x),
                        float(y),
                    )
                )

        for first, second in zip(coordinates, coordinates[1:]):
            if (
                isinstance(first, list)
                and isinstance(second, list)
                and len(first) >= 2
                and len(second) >= 2
                and all(isinstance(value, (int, float)) for value in first[:2] + second[:2])
            ):
                jump = distance(first, second)
                if jump > max_segment_jump:
                    issues.append(
                        Issue(
                            lane_id,
                            "large_coordinate_jump",
                            f"Two nearby points are {jump:.6f} units apart.",
                            float(second[0]),
                            float(second[1]),
                        )
                    )

        next_id = properties.get("next_id")
        terminal = bool(properties.get("terminal", False))

        if not next_id and not terminal:
            end = coordinates[-1]
            issues.append(
                Issue(
                    lane_id,
                    "missing_lane_connection",
                    "The lane does not name a next lane.",
                    float(end[0]),
                    float(end[1]),
                )
            )
            continue

        if next_id:
            next_lane = lanes.get(str(next_id))

            if next_lane is None:
                end = coordinates[-1]
                issues.append(
                    Issue(
                        lane_id,
                        "missing_lane_connection",
                        f"The next lane '{next_id}' does not exist.",
                        float(end[0]),
                        float(end[1]),
                    )
                )
                continue

            next_coordinates = (
                next_lane.get("geometry", {}).get("coordinates", [])
            )

            if next_coordinates:
                gap = distance(coordinates[-1], next_coordinates[0])

                if gap > connection_tolerance:
                    end = coordinates[-1]
                    issues.append(
                        Issue(
                            lane_id,
                            "disconnected_segment",
                            f"The gap to lane '{next_id}' is {gap:.6f}.",
                            float(end[0]),
                            float(end[1]),
                        )
                    )

    return issues
