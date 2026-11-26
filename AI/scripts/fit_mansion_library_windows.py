"""Fit openings to the existing native 212 cm window frames."""

import json
import sys
from pathlib import Path


path = Path(sys.argv[1])
plan = json.loads(path.read_text(encoding="utf-8"))
room = sys.argv[2] if len(sys.argv) > 2 else "LIB"
upper = room in ("MASTER", "M_DRESS", "SAFE_HALL") or room.startswith(("A_", "B_", "C_", "D_"))
windows = plan["rooms"]["F1" if upper else "G"]["windows"]
if room in ("LIVING", "KITCHEN"):
    step = sys.argv[3]
    assert step in ("glazing", "glazingeast"), step
    existing = [row for row in windows if row[:2] == [room, "N"]]
    main, main_width, second, second_width, first_centers = {
        "LIVING": (9.8, 1.35, 14.85, 1.5, (9.60,)),
        "KITCHEN": (21, 4.5, 26, 2.1, (19.8, 22.2)),
    }[room]
    original = [[room, "N", main, main_width, "OUT"], [room, "N", second, second_width, "OUT"]]
    first = [[room, "N", center, 1.90, "OUT"] for center in first_centers] + [original[1]]
    both = [*first[:-1], [room, "N", second, 1.90, "OUT"]]
    assert existing in (original, first, both), existing
    if step == "glazingeast":
        assert existing in (first, both)
    fitted = both if step == "glazingeast" or existing == both else first
else:
    side, center, old_width, new_width, new_centers, older_fits = {
        "LIB": ("S", 20, 4, 1.90, (18.8, 21.2), (2, 1.96)),
        "GUEST": ("W", 17.5, 3.7, 1.90, (16.3, 18.7), ()),
        "G_BATH": ("N", 2.1, 1.6, .80, (1.60, 2.60), ()),
        "A_BED": ("W", 6.2, 2.8, 1.90, (6.2,), ()),
        "B_BED": ("S", 18.35, 2.9, 1.90, (18.35,), ()),
        "B_BATH": ("S", 22.50, 1.15, .80, (22.50,), ()),
        "C_BED": ("S", 27.70, 4.0, 1.90, (26.50, 28.90), ()),
        "C_BATH": ("E", 2.30, 1.3, .80, (2.30,), ()),
        "D_BED": ("W", 17.20, 3.5, 1.90, (16.0, 18.4), ()),
        "D_BATH": ("N", 2.60, 2.1, .80, (2.60,), ()),
        "MASTER": ("N", 13.10, 3.5, 1.90, (11.90, 14.30), ()),
        "MUD": ("E", 15.70, 1.50, 1.90, (15.70,), ()),
        "LOCKERS": ("E", 20.80, 1.35, 1.90, (20.80,), ()),
        "UTILITY": ("E", 25.00, 1.50, 1.90, (25.00,), ()),
        "M_DRESS": ("E", 25.90, 1.80, 1.90, (25.90,), ()),
        "SAFE_HALL": ("E", 16.10, 1.20, .80, (16.10,), ()),
    }[room]
    adjoining = "TER_F" if room == "M_DRESS" else "OUT"
    original = [[room, side, center, old_width, adjoining]]
    fitted = [[room, side, coordinate, new_width, adjoining] for coordinate in new_centers]
    existing = [row for row in windows if row[:2] == [room, side]]
    previous = ([[room, side, coordinate, width, adjoining] for coordinate in new_centers] for width in older_fits)
    assert existing in (original, fitted, *previous), existing
if existing != fitted:
    index = windows.index(existing[0])
    windows[index:index + len(existing)] = fitted
    temporary = path.with_suffix(".pending.json")
    temporary.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)
