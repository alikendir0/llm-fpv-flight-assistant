from flight_safety.geofence import inside_geofence

# A simple square around (0,0).
SQUARE = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]


def test_point_inside():
    assert inside_geofence(0.0, 0.0, SQUARE) is True


def test_point_outside():
    assert inside_geofence(2.0, 0.0, SQUARE) is False


def test_empty_geofence_allows_all():
    # No geofence configured => unconstrained (return True).
    assert inside_geofence(99.0, 99.0, []) is True
