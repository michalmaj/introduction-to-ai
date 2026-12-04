"""Wording helpers shared by the generated blocks."""

from __future__ import annotations


def plural(lang: str, count: int, one: str, few: str, many: str) -> str:
    """The count followed by the noun's form for it ("2 wartości", "5 przypisań", "1 value").

    Polish uses ``one`` for 1, ``few`` for 2–4, 22–24, … (but not 12–14), ``many``
    otherwise; English uses ``one`` for 1 and ``few`` otherwise.
    """
    if lang == "en":
        return f"{count} {one if count == 1 else few}"
    if count == 1:
        return f"{count} {one}"
    if count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        return f"{count} {few}"
    return f"{count} {many}"
