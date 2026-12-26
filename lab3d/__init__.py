"""lab3d - a small modelling toolkit that runs the same on Windows, Linux and Termux.

Units are millimetres. Z is up. Models are plain trimesh.Trimesh objects.
"""
from .csg import backend_name, difference, extrude, intersection, union
from .shapes import (box, circle, cylinder, loft, move, on_bed, polygon_ngon, rect,
                     rounded_box, rounded_rect, rotate, slot, text_polys, text_width, thread,
                     upright)
from .gears import gear_outline
from .check import check, require_ok
from .export import save_3mf, save_stl

__all__ = ["backend_name", "difference", "extrude", "intersection", "union", "box", "circle",
           "cylinder", "move", "on_bed", "polygon_ngon", "rect", "rounded_box", "rounded_rect",
           "rotate", "slot", "text_polys", "text_width", "thread", "upright", "loft", "gear_outline", "check",
           "require_ok",
           "save_3mf", "save_stl"]
