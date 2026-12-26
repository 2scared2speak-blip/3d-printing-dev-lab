"""Virtual assembly: do the multi-part designs fit together without colliding?"""
import p11_drawer_organizer as p11
import p14_spur_gears as p14
import p15_threaded_container as p15
import p19_hinged_box as p19
import p20_snap_box as p20
import p21_modular_rack as p21
import p24_gear_demo as p24
import pytest
from lab3d import intersection, move, rotate


def overlap(a, b):
    """Shared volume of two solids in cubic millimetres."""
    both = intersection(a, b)
    return 0.0 if both.is_empty else abs(both.volume)


def test_drawer_bins_lock_without_overlap():
    a = p11.build(1, 1)
    lo = a.bounds[0][0]
    right = a.bounds[1][0]
    b = move(a, (50.0, 0, 0))
    assert overlap(a, b) < 0.01
    assert lo + 50 < right, "the dovetail must reach into its neighbour"
    assert overlap(a, move(b, (1.5, 0, 0))) > 1, "pulling apart must be blocked"


def test_lid_screws_onto_jar():
    jar, lid = p15.build()
    # The lid cavity's thread starts 2.4 mm above the lid base; the jar's at height - 1.
    closed = rotate(lid, 180, "x")
    top = closed.bounds[1][2]
    best = min(overlap(jar, move(rotate(closed, turn, "z"), (0, 0, 45 + 0.5 - closed.bounds[0][2])))
               for turn in range(0, 360, 20))
    assert best < 1.0
    assert top == pytest.approx(0, abs=0.01)


def test_hinge_halves_close():
    base, lid = p19.build()
    flipped = rotate(lid, 180, "x")
    flipped = move(flipped, (0, 0, 22.0 + 10.0))
    # Rotating about X mirrors Y, so turn the lid around to bring its hinge to the back.
    flipped = rotate(flipped, 180, "z")
    hinge_base, hinge_lid = base.bounds[1][1], flipped.bounds[1][1]
    assert hinge_base == pytest.approx(hinge_lid, abs=0.05)
    assert overlap(base, flipped) < 0.5


def test_snap_lid_fits_and_holds():
    base, lid = p20.build()
    closed = move(rotate(lid, 180, "x"), (0, 0, 27.0 + 2.0))
    assert overlap(base, closed) < 0.01
    lifted = move(closed, (0, 0, 1.5))
    assert overlap(base, lifted) > 0.5, "lifting the lid must run the hooks into the window"


def test_rack_modules_stack():
    a = p21.build()
    assert overlap(a, move(a, (0, 0, 50.0))) < 0.01


@pytest.mark.parametrize("module,big,small", [(2.0, 24, 12), (2.5, 24, 12)])
def test_gears_mesh(module, big, small):
    a, b = p14.build(module, big), p14.build(module, small)
    distance = module * (big + small) / 2 + 0.2
    # A gap faces a tooth when the small gear is turned by half a tooth pitch.
    b = move(rotate(b, 180 + 180 / small, "z"), (distance, 0, 0))
    assert overlap(a, b) < 0.5
    assert overlap(a, move(b, (-1.5, 0, 0))) > 5


def test_demo_parts_are_positioned():
    parts = p24.build()
    base = parts["base"][0]
    gear, at = parts["gear_big"]
    assert overlap(base, move(gear, at)) < 0.01
