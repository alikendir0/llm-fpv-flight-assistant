from shapely.geometry import Point, Polygon


def inside_geofence(lat: float, lon: float, vertices: list[tuple[float, float]]) -> bool:
    """True if (lat, lon) is inside the polygon. Empty polygon => unconstrained (True)."""
    if not vertices:
        return True
    if len(vertices) < 3:
        return False  # a polygon needs >= 3 vertices; treat as invalid/forbidden
    poly = Polygon(vertices)
    return poly.covers(Point(lat, lon))  # covers() includes boundary
