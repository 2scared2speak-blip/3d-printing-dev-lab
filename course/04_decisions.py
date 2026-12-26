"""Lesson 4 - Decisions. if / elif / else choose which lines run."""
K2_BUILD = 260

for size in (120, 255, 300):
    if size > K2_BUILD:
        print(f"{size} mm: too big for the K2, split the part")
    elif size > K2_BUILD - 10:
        print(f"{size} mm: fits, but leaves no room for a brim")
    else:
        print(f"{size} mm: fits")
