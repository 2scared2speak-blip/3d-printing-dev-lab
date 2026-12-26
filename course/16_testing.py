"""Lesson 16 - Tests. Small checks that run in a second and catch mistakes for years.

Run with: python -m pytest 16_testing.py      (or run the file directly)
"""


def clearance_hole(screw):
    """Hole for a screw to pass through, with room for FDM holes printing small."""
    return round(screw + 0.4, 2)


def test_common_sizes():
    assert clearance_hole(3) == 3.4
    assert clearance_hole(4) == 4.4


def test_hole_is_always_larger():
    assert all(clearance_hole(d) > d for d in (2, 2.5, 3, 5, 8))


if __name__ == "__main__":
    test_common_sizes()
    test_hole_is_always_larger()
    print("2 tests passed")
